# src/deepseek_reasoner.py
import ollama
import json
import time
import re
from typing import Dict, Any, List, Optional
from symbolic_solvers import FastSymbolicSolver, Problem, ProblemType

class DeepSeekHRMReasoner:
    """HRM-inspired reasoning using DeepSeek-R1 models"""
    
    def __init__(self):
        # Model configuration
        self.planner_model = "deepseek-r1:8b"    # High-level reasoning
        self.executor_model = "deepseek-r1:1.5b"  # Fast execution
        
        # Components
        self.symbolic_solver = FastSymbolicSolver()
        
        # Statistics
        self.stats = {
            "total_queries": 0,
            "symbolic_solved": 0,
            "deepseek_planned": 0,
            "deepseek_executed": 0,
            "avg_response_time": 0,
            "total_time": 0
        }
        
        # Verify models are available
        self._verify_models()
    
    def _verify_models(self):
        """Check that required models are available"""
        try:
            # Quick test of models
            print("🔍 Verifying DeepSeek models...")
            
            # Test smaller model first
            response1 = ollama.generate(model=self.executor_model, prompt="Hi", options={"num_predict": 5})
            print(f"✅ {self.executor_model} is working")
            
            # Test larger model
            response2 = ollama.generate(model=self.planner_model, prompt="Hi", options={"num_predict": 5})
            print(f"✅ {self.planner_model} is working")
            
            print("🚀 DeepSeek models verified and ready!")
        except Exception as e:
            print(f"❌ Model verification failed: {e}")
            print(f"Please ensure Ollama is running: ollama serve")
            print(f"And models are downloaded: ollama pull {self.planner_model} && ollama pull {self.executor_model}")
    
    def solve(self, query: str, problem_type: str = None) -> Dict[str, Any]:
        """Main reasoning interface"""
        start_time = time.time()
        self.stats["total_queries"] += 1
        
        print(f"🧠 Processing: {query[:50]}{'...' if len(query) > 50 else ''}")
        
        # Step 1: Parse and classify the problem
        problem = self._parse_problem(query, problem_type)
        print(f"📋 Problem type detected: {problem.type.value}")
        
        # Step 2: Try symbolic solving first (fastest path)
        if self.symbolic_solver.can_solve_fast(problem):
            print("🚀 Attempting symbolic solving...")
            result = self.symbolic_solver.solve_fast(problem)
            if result and result.get("success"):
                self.stats["symbolic_solved"] += 1
                elapsed = time.time() - start_time
                self.stats["total_time"] += elapsed
                self._update_avg_time()
                
                print(f"✅ Solved symbolically in {elapsed:.3f}s")
                
                return {
                    **result,
                    "method": "symbolic",
                    "model": "algorithmic",
                    "reasoning_time": elapsed,
                    "tokens_used": 0,
                    "query": query
                }
        
        # Step 3: Use DeepSeek hierarchical reasoning
        print("🤖 Using DeepSeek hierarchical reasoning...")
        return self._deepseek_reasoning(problem, start_time, query)
    
    def _deepseek_reasoning(self, problem: Problem, start_time: float, original_query: str) -> Dict[str, Any]:
        """Two-phase DeepSeek reasoning (plan → execute)"""
        
        # Phase 1: High-level planning with larger model
        print(f"📋 Planning with {self.planner_model}...")
        plan_result = self._generate_plan(problem)
        self.stats["deepseek_planned"] += 1
        
        # Phase 2: Execute plan with faster model
        print(f"⚡ Executing with {self.executor_model}...")
        execution_result = self._execute_plan(plan_result["plan"], problem)
        self.stats["deepseek_executed"] += 1
        
        elapsed = time.time() - start_time
        self.stats["total_time"] += elapsed
        self._update_avg_time()
        
        print(f"✅ Completed hierarchical reasoning in {elapsed:.2f}s")
        
        return {
            "solution": execution_result["final_answer"],
            "plan": plan_result["plan"],
            "reasoning_steps": execution_result["steps"],
            "method": "deepseek_hierarchical",
            "planner_model": self.planner_model,
            "executor_model": self.executor_model,
            "reasoning_time": elapsed,
            "tokens_used": plan_result["tokens"] + execution_result["tokens"],
            "success": True,
            "query": original_query
        }
    
    def _generate_plan(self, problem: Problem) -> Dict[str, Any]:
        """Generate high-level reasoning plan"""
        
        planning_prompt = f"""<thinking>
I need to solve this {problem.type.value} problem: {problem.data}

Let me think through this step by step:
1. What type of problem is this exactly?
2. What approach should I use?
3. What are the key steps needed?
4. Are there any constraints or special considerations?
</thinking>

Problem: {problem.data}
Type: {problem.type.value}
Goal: {problem.goal}

Please create a clear, step-by-step plan to solve this problem. Be specific about the approach and methods to use.

Plan:"""
        
        try:
            response = ollama.generate(
                model=self.planner_model,
                prompt=planning_prompt,
                options={
                    "temperature": 0.1,  # Low temperature for consistent planning
                    "top_p": 0.9,
                    "num_predict": 300
                }
            )
            
            return {
                "plan": response["response"],
                "tokens": response.get("eval_count", 0),
                "model_used": self.planner_model
            }
        except Exception as e:
            print(f"⚠️ Planning error: {e}")
            return {
                "plan": f"Error in planning: {e}",
                "tokens": 0,
                "model_used": self.planner_model
            }
    
    def _execute_plan(self, plan: str, problem: Problem) -> Dict[str, Any]:
        """Execute the plan step by step"""
        
        execution_prompt = f"""Execute this plan step by step for the given problem:

PLAN:
{plan}

PROBLEM: {problem.data}

Please execute each step clearly and provide the final answer. Show your work and reasoning.

Execution:"""
        
        try:
            response = ollama.generate(
                model=self.executor_model,
                prompt=execution_prompt,
                options={
                    "temperature": 0.2,  # Slightly higher for more detailed execution
                    "top_p": 0.9,
                    "num_predict": 400
                }
            )
            
            execution_text = response["response"]
            
            # Extract final answer (simple pattern matching)
            final_answer = self._extract_final_answer(execution_text)
            
            return {
                "final_answer": final_answer,
                "steps": execution_text,
                "tokens": response.get("eval_count", 0),
                "model_used": self.executor_model
            }
        except Exception as e:
            print(f"⚠️ Execution error: {e}")
            return {
                "final_answer": f"Error in execution: {e}",
                "steps": f"Execution failed: {e}",
                "tokens": 0,
                "model_used": self.executor_model
            }
    
    def _parse_problem(self, query: str, problem_type: str = None) -> Problem:
        """Parse user query into structured problem"""
        
        # Auto-detect problem type if not specified
        if not problem_type:
            problem_type = self._detect_problem_type(query)
        
        # Convert string to enum
        try:
            ptype = ProblemType(problem_type.lower())
        except ValueError:
            ptype = ProblemType.GENERAL
        
        return Problem(
            type=ptype,
            data=query,
            constraints=[],
            goal="solve"
        )
    
    def _detect_problem_type(self, query: str) -> str:
        """Auto-detect problem type from query"""
        query_lower = query.lower()
        
        # Pattern matching for problem types
        if any(word in query_lower for word in ['maze', 'path', 'start', 'end', 'wall']):
            return "maze"
        elif any(word in query_lower for word in ['sudoku', 'grid', '9x9']):
            return "sudoku"
        elif any(word in query_lower for word in ['+', '-', '*', '/', 'calculate', 'math', 'factorial', '^', '**', 'what is', 'equals']):
            return "math"
        elif any(word in query_lower for word in ['logic', 'if', 'then', 'all', 'some', 'none', 'therefore']):
            return "logic"
        elif any(word in query_lower for word in ['optimize', 'minimize', 'maximize', 'best', 'efficient', 'algorithm']):
            return "optimization"
        else:
            return "general"
    
    def _extract_final_answer(self, execution_text: str) -> str:
        """Extract the final answer from execution text"""
        
        # Look for common answer patterns
        patterns = [
            r'(?:final answer|answer|result|solution):\s*(.+?)(?:\n|$)',
            r'(?:therefore|thus|so),?\s*(.+?)(?:\n|$)',
            r'(?:the answer is)\s*(.+?)(?:\n|$)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, execution_text.lower(), re.IGNORECASE | re.DOTALL)
            if match:
                answer = match.group(1).strip()
                if len(answer) > 3:  # Avoid single characters
                    return answer
        
        # Fallback: return the last meaningful sentence
        sentences = execution_text.split('\n')
        meaningful_sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]
        
        if meaningful_sentences:
            return meaningful_sentences[-1]
        
        return execution_text.strip()[:200] + "..." if len(execution_text) > 200 else execution_text.strip()
    
    def _update_avg_time(self):
        """Update average response time"""
        if self.stats["total_queries"] > 0:
            self.stats["avg_response_time"] = self.stats["total_time"] / self.stats["total_queries"]
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get detailed performance statistics"""
        total_queries = self.stats["total_queries"]
        
        if total_queries == 0:
            return {**self.stats, "status": "No queries processed yet"}
        
        return {
            **self.stats,
            "symbolic_solve_rate": (self.stats["symbolic_solved"] / total_queries) * 100,
            "deepseek_usage_rate": (self.stats["deepseek_planned"] / total_queries) * 100,
            "efficiency_score": (self.stats["symbolic_solved"] / total_queries) * 100,
            "status": f"Processed {total_queries} queries successfully"
        }
    
    def benchmark(self, test_cases: List[Dict[str, str]]) -> Dict[str, Any]:
        """Run benchmark on test cases"""
        results = []
        
        print(f"🏃 Running benchmark with {len(test_cases)} test cases...")
        
        for i, test_case in enumerate(test_cases):
            print(f"\n📊 Test {i+1}/{len(test_cases)}: {test_case['query'][:50]}...")
            
            result = self.solve(test_case["query"], test_case.get("type"))
            results.append({
                "query": test_case["query"],
                "expected_type": test_case.get("type"),
                "method_used": result["method"],
                "time": result["reasoning_time"],
                "success": result.get("success", True),
                "solution": result.get("solution", "No solution")[:100]
            })
        
        return {
            "test_results": results,
            "performance_stats": self.get_performance_stats(),
            "summary": {
                "total_tests": len(test_cases),
                "avg_time": sum(r["time"] for r in results) / len(results),
                "success_rate": sum(1 for r in results if r["success"]) / len(results) * 100
            }
        }

# Quick test
if __name__ == "__main__":
    print("🚀 Testing DeepSeek HRM-Inspired Reasoner")
    print("=" * 50)
    
    reasoner = DeepSeekHRMReasoner()
    
    # Test cases
    test_queries = [
        ("What is 25 * 37?", "math"),
        ("Calculate 12 factorial", "math"), 
        ("If all cats are animals and Fluffy is a cat, what can we conclude about Fluffy?", "logic"),
        ("What's the best sorting algorithm for large datasets?", "optimization"),
        ("Explain recursion in programming", "general")
    ]
    
    for query, ptype in test_queries:
        print(f"\n" + "="*60)
        print(f"🧠 Query: {query}")
        print(f"📋 Expected Type: {ptype}")
        print("-" * 60)
        
        result = reasoner.solve(query, ptype)
        
        print(f"📊 Method Used: {result['method']}")
        print(f"⏱️ Time: {result['reasoning_time']:.2f}s")
        print(f"💡 Solution: {result['solution']}")
        
        if result['method'] == 'deepseek_hierarchical':
            print(f"🔍 Plan: {result['plan'][:100]}...")
    
    # Show performance stats
    print("\n" + "="*60)
    print("📈 Final Performance Statistics:")
    print("-" * 60)
    stats = reasoner.get_performance_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")