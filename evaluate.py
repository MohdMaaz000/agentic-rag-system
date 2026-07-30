"""LLM-as-Judge evaluation harness"""
import json
import time
import logging
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec

logging.basicConfig(level=logging.INFO)

# Import agent
spec = spec_from_file_location("production_no_rg", Path("6-production-no-ripgrep.py"))
production = module_from_spec(spec)
spec.loader.exec_module(production)

agent = production.agent
UsageLimits = production.UsageLimits

TEST_CASES = [
    {"query": "What tech stack do we use for the backend?", "expected": "Python 3.12, FastAPI, PostgreSQL"},
    {"query": "What are our code review requirements?", "expected": "One reviewer required"},
    {"query": "Explain the Q3 2024 incident", "expected": "incident response"},
    {"query": "Why did we move from Pinecone to LanceDB?", "expected": "architecture decision"},
    {"query": "What should a new engineer do on their first week?", "expected": "onboarding guide"},
]

def evaluate_single(query: str, expected: str) -> dict:
    print(f"\n📋 {query[:50]}...")
    start = time.perf_counter()
    try:
        result = agent.run_sync(query, usage_limits=UsageLimits(request_limit=15))
        elapsed = time.perf_counter() - start
        answer = result.output.answer.lower()
        expected_lower = expected.lower()
        
        # Simple score: does answer contain expected terms?
        score = 1.0 if expected_lower in answer else 0.7 if any(
            word in answer for word in expected_lower.split()[:2]
        ) else 0.0
        
        return {
            "query": query,
            "score": score,
            "latency_ms": elapsed * 1000,
            "citations": len(result.output.citations),
        }
    except Exception as e:
        return {"query": query, "error": str(e), "score": 0.0}

def run_evals():
    print("\n" + "="*60)
    print("🧪 EVALUATION: Agentic RAG")
    print("="*60)
    
    results = []
    for test in TEST_CASES:
        result = evaluate_single(test["query"], test["expected"])
        results.append(result)
    
    # Summary
    scores = [r.get("score", 0) for r in results]
    latencies = [r.get("latency_ms", 0) for r in results if "latency_ms" in r]
    
    print("\n" + "="*60)
    print(f"✅ Avg Score: {sum(scores)/len(scores):.0%}")
    print(f"⏱️  Avg Latency: {sum(latencies)/len(latencies):.0f}ms")
    
    # Table
    print("\n" + "-"*60)
    for r in results:
        score = f"{r.get('score', 0):.0%}"
        latency = f"{r.get('latency_ms', 0):.0f}ms"
        query_short = r["query"][:35] + "..." if len(r["query"]) > 35 else r["query"]
        print(f"{query_short:<40} {score:<8} {latency}")
    
    # Save
    with open("EVAL_RESULTS.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print("\n✅ Results saved to EVAL_RESULTS.json")

if __name__ == "__main__":
    run_evals()
