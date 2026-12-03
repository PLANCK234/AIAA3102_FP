"""The agent's control loop state: history, limits, fallbacks and model selection.

The runner asks `next_decision(context)` and reports each outcome with
`record(config, result)`. The controller enforces the hard limits itself, so a
planner (LLM or not) can never exceed them:
  * no experiment after the experiment or time limit;
  * no stop before at least one experiment succeeded (while limits allow);
  * when the LLM budget or call limit is reached, stop and keep the best result;
  * when the LLM replies invalid JSON in two full rounds, the rule-based planner decides that step.
The final model is chosen by `select_final` (one-standard-error rule), not by the planner.
"""

from __future__ import annotations

from agent.llm_client import LLMBudgetExhausted, LLMCallError
from agent.planner import DecisionError, RuleBasedPlanner
from runtime.schemas import (
    ENSEMBLE_ALGORITHM,
    AgentDecision,
    ExperimentConfig,
    ExperimentResult,
    PlanningContext,
    standard_error,
)


class AgentController:
    def __init__(self, planner, metric: str, fallback_planner=None, log=None):
        self.planner = planner
        self.metric = metric
        self.fallback = fallback_planner if fallback_planner is not None else RuleBasedPlanner()
        self.log = log or (lambda event, **fields: None)
        self.history: list[tuple[ExperimentConfig, ExperimentResult]] = []
        self.llm_available = True

    # ------------------------------------------------------------------ #
    def next_decision(self, context: PlanningContext) -> AgentDecision:
        if context.remaining_experiments <= 0:
            return self._stop("Experiment limit reached", "max_experiments_reached")
        if context.remaining_seconds <= 0:
            return self._stop("Time limit reached", "time_limit_reached")

        decision = self._ask_planner(context)
        if decision.action == "stop" and self.best_result is None:
            self.log("stop_overruled", reason="No successful experiment yet; asking the fallback planner")
            decision = self.fallback.plan(context)
        return decision

    def _ask_planner(self, context: PlanningContext) -> AgentDecision:
        if not self.llm_available and self.planner is not self.fallback:
            return self._stop_or_fallback(context, "LLM unavailable earlier in this run", "llm_unavailable")
        try:
            return self.planner.plan(context)
        except LLMBudgetExhausted as error:
            self.llm_available = False
            return self._stop_or_fallback(context, f"LLM budget/call limit: {error}", "llm_budget_exhausted")
        except DecisionError as first_error:
            self.log("planner_retry_round", reason=str(first_error))
            try:
                return self.planner.plan(context)
            except DecisionError as error:
                self.log("planner_fallback", reason=str(error))
            except LLMCallError as error:  # budget/limit/unknown usage during the second round
                self.llm_available = False
                return self._stop_or_fallback(context, f"LLM call failed: {error}", "llm_call_failed")
            decision = self.fallback.plan(context)
            return AgentDecision(decision.action, "Fallback after invalid LLM replies: " + decision.reason,
                                 decision.experiment, decision.stop_condition)
        except LLMCallError as error:
            # Usage of the failed call is unknown: never call the LLM again in this run.
            self.llm_available = False
            return self._stop_or_fallback(context, f"LLM call failed: {error}", "llm_call_failed")

    def _stop_or_fallback(self, context: PlanningContext, reason: str, condition: str) -> AgentDecision:
        if self.best_result is not None:
            return self._stop(reason + "; keeping the best validated model", condition)
        self.log("planner_fallback", reason=reason + "; no model yet, using rule-based planner")
        return self.fallback.plan(context)

    @staticmethod
    def _stop(reason: str, condition: str) -> AgentDecision:
        return AgentDecision("stop", reason, stop_condition=condition)

    # ------------------------------------------------------------------ #
    def record(self, config: ExperimentConfig, result: ExperimentResult) -> None:
        self.history.append((config, result))

    @property
    def best(self) -> tuple[ExperimentConfig, ExperimentResult] | None:
        """Highest validation score on the task metric; ties keep the earlier experiment."""
        best, best_score = None, float("-inf")
        for config, result in self.history:
            score = result.score(self.metric)
            if score is not None and score > best_score:
                best, best_score = (config, result), score
        return best

    @property
    def best_result(self) -> ExperimentResult | None:
        return None if self.best is None else self.best[1]

    def select_final(self, validation_rows: int) -> tuple[ExperimentConfig, ExperimentResult, str] | None:
        """One-standard-error rule. The highest validation score among many experiments is
        biased upwards (the winner's curse), and an ensemble whose members were picked on the
        same validation rows is biased the most. So when a single model scores within one
        standard error of the best, deliver the best such single model instead of an ensemble."""
        best = self.best
        if best is None:
            return None
        top = best[1].score(self.metric)
        margin = standard_error(top, validation_rows)
        rule = (f"highest validation {self.metric} ({top:.4f}); one standard error on {validation_rows} "
                f"validation rows = {margin:.4f}")
        if best[0].algorithm != ENSEMBLE_ALGORITHM:
            return best[0], best[1], rule
        singles = [(c, r) for c, r in self.history if c.algorithm != ENSEMBLE_ALGORITHM
                   and r.score(self.metric) is not None and r.score(self.metric) >= top - margin]
        if not singles:
            return best[0], best[1], rule + "; no single model within one standard error, ensemble kept"
        config, result = max(singles, key=lambda item: (item[1].score(self.metric), -item[1].experiment_id))
        return config, result, (rule + f"; single model #{result.experiment_id} "
                                f"({result.score(self.metric):.4f}) is within one standard error of ensemble "
                                f"#{best[1].experiment_id}, so the simpler single model is delivered")
