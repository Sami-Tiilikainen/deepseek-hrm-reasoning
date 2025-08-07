# src/symbolic_solvers.py
import numpy as np
import heapq
import re
import math
from typing import List, Tuple, Dict, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum

class ProblemType(Enum):
    MAZE = "maze"
    SUDOKU = "sudoku"
    MATH = "math"
    LOGIC = "logic"
    OPTIMIZATION = "optimization"
    GENERAL = "general"

@dataclass
class Problem:
    type: ProblemType
    data: Any
    constraints: List[str]
    goal: str
    difficulty: str = "medium"

class FastSymbolicSolver:
    """Lightning-fast symbolic solutions for well-defined problems"""
    
    def __init__(self):
        self.solve_count = 0
        self.total_time = 0
    
    def can_solve_fast(self, problem: Problem) -> bool:
        """Check if we can solve this symbolically in milliseconds"""
        fast_solvable = {
            ProblemType.MAZE: self._is_simple_maze,
            ProblemType.MATH: self._is_simple_math,
            ProblemType.SUDOKU: self._is_simple_sudoku
        }
        
        checker = fast_solvable.get(problem.type)
        if checker:
            return checker(problem.data)
        return False
    
    def solve_fast(self, problem: Problem) -> Optional[Dict[str, Any]]:
        """Solve problem using pure symbolic/algorithmic methods"""
        if problem.type == ProblemType.MAZE:
            return self._solve_maze_bfs(problem)
        elif problem.type == ProblemType.MATH:
            return self._solve_math_symbolic(problem)
        elif problem.type == ProblemType.SUDOKU:
            return self._solve_sudoku_backtrack(problem)
        return None
    
    def _is_simple_maze(self, maze_data: Any) -> bool:
        """Check if maze is simple enough for BFS"""
        if isinstance(maze_data, str):
            lines = maze_data.strip().split('\n')
            return len(lines) <= 20 and all(len(line) <= 20 for line in lines)
        return False
    
    def _is_simple_math(self, math_data: Any) -> bool:
        """Check if math problem is basic arithmetic"""
        if isinstance(math_data, str):
            # Simple arithmetic patterns
            patterns = [
                r'^\d+\s*[\+\-\*\/]\s*\d+$',  # Basic arithmetic
                r'.*\d+\s*[\+\-\*\/]\s*\d+.*',  # Arithmetic in sentence
                r'.*factorial.*\d+.*',   # Factorials
                r'.*\d+\s*\^.*',         # Powers
                r'.*\d+\s*\*\*.*'        # Python powers
            ]
            return any(re.search(pattern, math_data.lower()) for pattern in patterns)
        return False
    
    def _is_simple_sudoku(self, sudoku_data: Any) -> bool:
        """Check if sudoku has enough filled cells for easy solving"""
        if isinstance(sudoku_data, str):
            filled_cells = len([c for c in sudoku_data if c.isdigit() and c != '0'])
            return filled_cells >= 40  # Easy sudokus have many clues
        return False
    
    def _solve_maze_bfs(self, problem: Problem) -> Dict[str, Any]:
        """Solve maze using breadth-first search"""
        maze_str = problem.data
        lines = maze_str.strip().split('\n')
        maze = [[c for c in line] for line in lines]
        
        # Find start (S) and end (E)
        start = end = None
        for i, row in enumerate(maze):
            for j, cell in enumerate(row):
                if cell in ['S', 's', '1']:
                    start = (i, j)
                elif cell in ['E', 'e', '2']:
                    end = (i, j)
        
        if not start or not end:
            return {"error": "No start or end found", "success": False}
        
        # BFS pathfinding
        queue = [(start, [start])]
        visited = {start}
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        
        while queue:
            (x, y), path = queue.pop(0)
            
            if (x, y) == end:
                return {
                    "solution": f"Path found: {' → '.join([f'({p[0]},{p[1]})' for p in path])}",
                    "path": path,
                    "steps": len(path) - 1,
                    "method": "BFS",
                    "success": True
                }
            
            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                
                if (0 <= nx < len(maze) and 0 <= ny < len(maze[0]) and 
                    maze[nx][ny] not in ['#', 'X', 'x'] and (nx, ny) not in visited):
                    visited.add((nx, ny))
                    queue.append(((nx, ny), path + [(nx, ny)]))
        
        return {"error": "No path found", "success": False}
    
    def _solve_math_symbolic(self, problem: Problem) -> Dict[str, Any]:
        """Solve basic math problems"""
        math_str = problem.data.lower().replace(' ', '')
        
        # Basic arithmetic - enhanced pattern
        arithmetic_patterns = [
            r'(\d+)\s*([\+\-\*\/])\s*(\d+)',
            r'what.*is.*(\d+)\s*([\+\-\*\/])\s*(\d+)',
            r'calculate.*(\d+)\s*([\+\-\*\/])\s*(\d+)'
        ]
        
        for pattern in arithmetic_patterns:
            match = re.search(pattern, problem.data.lower())
            if match:
                groups = match.groups()
                if len(groups) >= 3:
                    try:
                        a, op, b = groups[-3], groups[-2], groups[-1]
                        a, b = float(a), float(b)
                        
                        operations = {
                            '+': lambda x, y: x + y,
                            '-': lambda x, y: x - y,
                            '*': lambda x, y: x * y,
                            '/': lambda x, y: x / y if y != 0 else float('inf')
                        }
                        
                        if op in operations:
                            result = operations[op](a, b)
                            # Format result nicely
                            if result == int(result):
                                result = int(result)
                            
                            return {
                                "solution": f"{a} {op} {b} = {result}",
                                "result": result,
                                "expression": f"{a} {op} {b}",
                                "method": "arithmetic",
                                "success": True
                            }
                    except (ValueError, ZeroDivisionError):
                        continue
        
        # Factorial
        factorial_patterns = [
            r'(\d+)\s*!',
            r'(\d+)\s*factorial',
            r'factorial.*?(\d+)'
        ]
        
        for pattern in factorial_patterns:
            match = re.search(pattern, math_str)
            if match:
                try:
                    n = int(match.group(1))
                    if 0 <= n <= 20:  # Prevent huge factorials
                        result = math.factorial(n)
                        return {
                            "solution": f"{n}! = {result}",
                            "result": result,
                            "expression": f"{n}!",
                            "method": "factorial",
                            "success": True
                        }
                except ValueError:
                    continue
        
        # Powers
        power_patterns = [
            r'(\d+)\s*\^\s*(\d+)',
            r'(\d+)\s*\*\*\s*(\d+)',
            r'(\d+)\s*to\s*the\s*power\s*of\s*(\d+)'
        ]
        
        for pattern in power_patterns:
            match = re.search(pattern, math_str)
            if match:
                try:
                    base, exp = match.groups()
                    base, exp = float(base), float(exp)
                    if abs(base) <= 100 and abs(exp) <= 10:  # Prevent huge numbers
                        result = base ** exp
                        if result == int(result):
                            result = int(result)
                        return {
                            "solution": f"{base}^{exp} = {result}",
                            "result": result,
                            "expression": f"{base}^{exp}",
                            "method": "exponentiation",
                            "success": True
                        }
                except (ValueError, OverflowError):
                    continue
        
        return {"error": "Math problem too complex for symbolic solving", "success": False}
    
    def _solve_sudoku_backtrack(self, problem: Problem) -> Dict[str, Any]:
        """Simple sudoku solver - placeholder for now"""
        return {"error": "Sudoku solver not implemented yet", "success": False}

class ConstraintSolver:
    """Handle constraint satisfaction problems"""
    
    def solve_csp(self, variables: List[str], domains: Dict[str, List], 
                  constraints: List[callable]) -> Optional[Dict[str, Any]]:
        """Backtracking CSP solver"""
        assignment = {}
        
        def is_consistent(var, value):
            assignment[var] = value
            for constraint in constraints:
                try:
                    if not constraint(assignment):
                        del assignment[var]
                        return False
                except:
                    del assignment[var]
                    return False
            del assignment[var]
            return True
        
        def backtrack():
            if len(assignment) == len(variables):
                return assignment.copy()
            
            unassigned = [v for v in variables if v not in assignment]
            var = unassigned[0]  # Simple variable ordering
            
            for value in domains[var]:
                if is_consistent(var, value):
                    assignment[var] = value
                    result = backtrack()
                    if result:
                        return result
                    del assignment[var]
            return None
        
        return backtrack()

# Quick test
if __name__ == "__main__":
    solver = FastSymbolicSolver()
    
    print("🧪 Testing Symbolic Solver")
    print("=" * 30)
    
    # Test math
    math_problems = [
        "What is 25 + 37?",
        "Calculate 15 * 23", 
        "12 factorial",
        "2^8",
        "100 / 4"
    ]
    
    for problem_text in math_problems:
        math_problem = Problem(
            type=ProblemType.MATH,
            data=problem_text,
            constraints=[],
            goal="calculate"
        )
        
        if solver.can_solve_fast(math_problem):
            result = solver.solve_fast(math_problem)
            if result["success"]:
                print(f"✅ {problem_text} → {result['solution']}")
            else:
                print(f"❌ {problem_text} → {result['error']}")
        else:
            print(f"⏭️ {problem_text} → Too complex for symbolic")
    
    print("\n🗺️ Testing Maze Solver")
    # Test maze
    simple_maze = """S.#.
..#.
..#E
####"""
    
    maze_problem = Problem(
        type=ProblemType.MAZE,
        data=simple_maze,
        constraints=[],
        goal="find_path"
    )
    
    if solver.can_solve_fast(maze_problem):
        result = solver.solve_fast(maze_problem)
        if result["success"]:
            print(f"✅ Maze solved: {result['steps']} steps")
            print(f"   Path: {result['solution']}")
        else:
            print(f"❌ Maze failed: {result['error']}")
    else:
        print("⏭️ Maze too complex for symbolic")