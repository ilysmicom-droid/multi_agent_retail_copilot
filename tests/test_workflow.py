from agents.data_agent import DataProcessingAgent
from agents.strategy_agent import StrategyPlanningAgent
from agents.content_agent import ContentGenerationAgent


def test_workflow_smoke():
    features = DataProcessingAgent("data").run()
    assert len(features) > 0
    strategy = StrategyPlanningAgent().run(features)
    assert "strategies" in strategy
    assets = ContentGenerationAgent().run(strategy)
    assert len(assets["assets"]) == len(features)
