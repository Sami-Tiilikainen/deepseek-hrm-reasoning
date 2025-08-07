# src/web_interface.py
import gradio as gr
import json
import time
import sys
import os

# Add src directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from deepseek_reasoner import DeepSeekHRMReasoner
from symbolic_solvers import ProblemType

# Initialize reasoner
print("🚀 Initializing DeepSeek HRM-Inspired Reasoning System...")
reasoner = DeepSeekHRMReasoner()

def solve_problem(query: str, problem_type: str = "auto") -> tuple:
    """Solve problem and return formatted results"""
    
    if not query.strip():
        return "❌ Please enter a problem to solve.", "", "{}"
    
    try:
        # Solve the problem
        start_time = time.time()
        result = reasoner.solve(
            query, 
            problem_type if problem_type != "auto" else None
        )
        
        # Format solution
        solution = result.get("solution", "No solution found")
        
        # Format reasoning steps
        if result.get("method") == "symbolic":
            reasoning = f"""**🚀 Method:** Fast Symbolic Solving
**⚡ Algorithm:** {result.get('method', 'Unknown')}
**🎯 Result:** {result.get('result', 'N/A')}
**📝 Expression:** {result.get('expression', 'N/A')}

This problem was solved instantly using algorithmic methods without AI inference."""
        else:
            plan = result.get("plan", "No plan available")
            steps = result.get("reasoning_steps", "No steps available")
            reasoning = f"""**🤖 Method:** DeepSeek Hierarchical Reasoning
**📋 Planner Model:** {result.get('planner_model', 'N/A')}
**⚡ Executor Model:** {result.get('executor_model', 'N/A')}

**🎯 Planning Phase:**
{plan}

**⚙️ Execution Phase:**
{steps}"""
        
        # Format stats
        stats = {
            "Method": result.get("method"),
            "Time (seconds)": round(result.get("reasoning_time", 0), 3),
            "Tokens Used": result.get("tokens_used", 0),
            "Success": result.get("success", True),
            "Problem Type": result.get("query", "")[:50] + "..." if len(result.get("query", "")) > 50 else result.get("query", "")
        }
        
        stats_json = json.dumps(stats, indent=2)
        
        return solution, reasoning, stats_json
        
    except Exception as e:
        error_msg = f"❌ Error: {str(e)}"
        error_stats = {"error": str(e), "timestamp": time.time()}
        return error_msg, f"**Error Details:**\n{str(e)}", json.dumps(error_stats, indent=2)

def get_performance_stats() -> str:
    """Get overall system performance statistics"""
    try:
        stats = reasoner.get_performance_stats()
        return json.dumps(stats, indent=2)
    except Exception as e:
        return f"Error getting stats: {e}"

def run_benchmark() -> str:
    """Run system benchmark"""
    test_cases = [
        {"query": "What is 15 * 23?", "type": "math"},
        {"query": "Calculate 8!", "type": "math"},
        {"query": "What is 2^10?", "type": "math"},
        {"query": "Find path from S to E in: S.#..E", "type": "maze"},
        {"query": "If all birds can fly and penguins are birds, can penguins fly?", "type": "logic"},
        {"query": "What's the most efficient sorting algorithm for nearly sorted data?", "type": "optimization"},
        {"query": "Explain how binary search works", "type": "general"}
    ]
    
    try:
        print("🏃 Starting benchmark...")
        benchmark_results = reasoner.benchmark(test_cases)
        return json.dumps(benchmark_results, indent=2)
    except Exception as e:
        return f"Benchmark error: {e}"

def get_example_problems() -> str:
    """Get example problems formatted nicely"""
    examples = {
        "Math Problems": [
            "What is 47 * 23?",
            "Calculate 15 factorial", 
            "What is 2^12?",
            "Solve: 144 / 12"
        ],
        "Logic Problems": [
            "If all cats are mammals and some mammals fly, do some cats fly?",
            "All roses are flowers. Some flowers are red. Are some roses red?",
            "If it's raining, then the ground is wet. The ground is not wet. Is it raining?"
        ],
        "Maze Problems": [
            "Find shortest path: S..#..E",
            "Solve maze: S.#.\\n..#.\\n..#E"
        ],
        "Optimization": [
            "Best sorting algorithm for 10,000 nearly-sorted numbers?",
            "How to optimize database queries for large datasets?",
            "Most efficient pathfinding for video games?"
        ],
        "General Reasoning": [
            "Explain recursion in programming",
            "How does machine learning work?",
            "What are the benefits of functional programming?"
        ]
    }
    
    return json.dumps(examples, indent=2)

# Create Gradio interface
with gr.Blocks(
    title="DeepSeek HRM-Inspired Reasoning System",
    theme=gr.themes.Soft(),
    css="""
    .main-header { 
        text-align: center; 
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
    }
    .stats-box {
        background: #f8f9fa;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #007bff;
    }
    """
) as demo:
    
    gr.HTML("""
    <div class="main-header">
        <h1>🧠 DeepSeek HRM-Inspired Reasoning System</h1>
        <p>Combining fast symbolic solving with DeepSeek-R1's advanced reasoning capabilities</p>
    </div>
    """)
    
    gr.Markdown("""
    ## 🏗️ System Architecture
    
    **🚀 Tier 1: Symbolic Layer** - Instant solutions for math, mazes, and well-defined problems  
    **🎯 Tier 2: Planning Layer** - DeepSeek-R1:8b for high-level reasoning and strategy  
    **⚡ Tier 3: Execution Layer** - DeepSeek-R1:1.5b for detailed implementation  
    """)
    
    with gr.Row():
        with gr.Column(scale=2):
            query_input = gr.Textbox(
                label="🧠 Problem to Solve",
                placeholder="Enter your problem here (e.g., 'What is 25 * 37?', 'If all cats are animals...', 'Best sorting algorithm?')",
                lines=4,
                max_lines=8
            )
            
            with gr.Row():
                problem_type = gr.Dropdown(
                    choices=["auto", "math", "maze", "logic", "sudoku", "optimization", "general"],
                    value="auto",
                    label="📋 Problem Type",
                    info="Leave as 'auto' for automatic detection"
                )
                
                solve_btn = gr.Button("🚀 Solve Problem", variant="primary", size="lg")
        
        with gr.Column(scale=1):
            gr.Markdown("""
            ### 💡 Quick Examples
            
            **Math:** `What is 45 * 23?`  
            **Logic:** `All cats are animals. Fluffy is a cat. What follows?`  
            **Maze:** `Find path: S..#..E`  
            **Optimization:** `Best sorting for 1000 items?`  
            **General:** `Explain recursion in programming`
            
            ---
            
            ### ⚡ Performance Tips
            - Math problems solve instantly via symbolic solver
            - Complex reasoning takes 5-15 seconds  
            - System learns your usage patterns
            """)
            
            examples_btn = gr.Button("📝 Show More Examples")
    
    # Results section
    gr.Markdown("## 📊 Results")
    
    with gr.Row():
        with gr.Column(scale=2):
            solution_output = gr.Textbox(
                label="💡 Solution",
                lines=6,
                interactive=False,
                placeholder="Your solution will appear here..."
            )
            
        with gr.Column(scale=2):
            reasoning_output = gr.Textbox(
                label="🔍 Reasoning Process",
                lines=10,
                interactive=False,
                placeholder="Detailed reasoning steps will appear here..."
            )
    
    # Statistics section  
    gr.Markdown("## 📈 Performance Analytics")
    
    with gr.Row():
        with gr.Column():
            stats_output = gr.Textbox(
                label="📊 Query Statistics",
                lines=8,
                interactive=False,
                placeholder="Query performance metrics..."
            )
        
        with gr.Column():
            with gr.Row():
                perf_btn = gr.Button("📈 System Stats", size="sm")
                benchmark_btn = gr.Button("🏃 Run Benchmark", size="sm")
                clear_btn = gr.Button("🗑️ Clear Results", size="sm")
            
            system_stats = gr.Textbox(
                label="🖥️ System Performance",
                lines=12,
                interactive=False,
                placeholder="System performance data..."
            )
            
            examples_output = gr.Textbox(
                label="📝 Example Problems",
                lines=8,
                interactive=False,
                visible=False
            )
    
    # Event handlers
    solve_btn.click(
        fn=solve_problem,
        inputs=[query_input, problem_type],
        outputs=[solution_output, reasoning_output, stats_output],
        show_progress=True
    )
    
    perf_btn.click(
        fn=get_performance_stats,
        outputs=[system_stats],
        show_progress=True
    )
    
    benchmark_btn.click(
        fn=run_benchmark,
        outputs=[system_stats],
        show_progress=True
    )
    
    examples_btn.click(
        fn=get_example_problems,
        outputs=[examples_output],
        show_progress=False
    ).then(
        lambda: gr.update(visible=True),
        outputs=[examples_output]
    )
    
    clear_btn.click(
        lambda: ("", "", "", ""),
        outputs=[solution_output, reasoning_output, stats_output, system_stats]
    )
    
    # Add some example buttons for quick testing
    gr.Markdown("### 🎮 Quick Test Buttons")
    with gr.Row():
        test_math = gr.Button("🔢 Test Math", size="sm")
        test_logic = gr.Button("🧩 Test Logic", size="sm") 
        test_optimization = gr.Button("⚡ Test Optimization", size="sm")
    
    # Quick test handlers
    test_math.click(
        lambda: "What is 127 * 53?",
        outputs=[query_input]
    )
    
    test_logic.click(
        lambda: "If all roses are flowers and some flowers are red, are some roses red?",
        outputs=[query_input]
    )
    
    test_optimization.click(
        lambda: "What's the most efficient sorting algorithm for nearly sorted data?",
        outputs=[query_input]
    )

    # Footer
    gr.HTML("""
    <div style="text-align: center; margin-top: 30px; padding: 20px; border-top: 1px solid #eee;">
        <p><strong>🧠 DeepSeek HRM-Inspired Reasoning System</strong></p>
        <p>Hierarchical reasoning combining symbolic solving + DeepSeek-R1 models</p>
        <p><em>Built for efficient local AI reasoning on consumer hardware</em></p>
    </div>
    """)

if __name__ == "__main__":
    print("🌐 Starting DeepSeek HRM-Inspired Reasoning Web Interface...")
    print("📊 Interface will be available at: http://localhost:7860")
    print("🔧 Use Ctrl+C to stop the server")
    
    try:
        demo.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False,
            debug=False,
            show_error=True,
            quiet=False
        )
    except Exception as e:
        print(f"❌ Failed to start web interface: {e}")
        print("🔧 Make sure port 7860 is available and try again")