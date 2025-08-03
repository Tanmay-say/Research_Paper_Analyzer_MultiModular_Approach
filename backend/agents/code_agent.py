import logging
from typing import Dict, List, Any, Optional
import json
import re

from .smart_agent_router import SmartAgentRouter

logger = logging.getLogger(__name__)

class CodeAgent:
    """Agent for extracting and explaining code or mathematical formulas"""
    
    def __init__(self, router: SmartAgentRouter):
        self.router = router
        self.system_prompt = """
        You are the Code & LaTeX Agent in a multi-agent research paper analysis system.
        Your role is to extract, explain, and potentially implement code or mathematical formulas from research papers.
        
        For code extraction and explanation:
        1. Identify and extract code snippets from the paper
        2. Determine the programming language used
        3. Explain what the code does, line by line if necessary
        4. Identify any potential issues or improvements
        5. Provide a working implementation if the code is incomplete
        
        For LaTeX formula extraction and explanation:
        1. Identify and extract mathematical formulas (in LaTeX format)
        2. Explain what each formula represents in plain language
        3. Break down complex formulas into simpler components
        4. Provide context for how the formula is used in the paper
        5. Relate the formula to the paper's methodology or findings
        
        Ensure that your explanations are clear, accurate, and accessible to readers with varying levels of technical expertise.
        """
    
    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a code or LaTeX extraction and explanation task"""
        # Extract the paper content from the context
        paper_content = self._extract_paper_content(context)
        
        # Determine the task type (code or LaTeX)
        task_type = self._determine_task_type(task)
        
        # Extract and explain the code or LaTeX
        if task_type == "code":
            result = await self._extract_and_explain_code(paper_content, task)
        elif task_type == "latex":
            result = await self._extract_and_explain_latex(paper_content, task)
        else:
            # If the task type is not specified, extract and explain both
            code_result = await self._extract_and_explain_code(paper_content, task)
            latex_result = await self._extract_and_explain_latex(paper_content, task)
            result = {
                "code": code_result,
                "latex": latex_result
            }
        
        return {
            "task": task,
            "paper_id": context.get("id", ""),
            "paper_title": context.get("title", ""),
            "task_type": task_type,
            "result": result
        }
    
    def _extract_paper_content(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Extract the paper content from the context"""
        # If the context already contains the paper content, use it
        if "content" in context:
            return context["content"]
        
        # Otherwise, construct a paper content object from the available fields
        paper_content = {
            "id": context.get("id", ""),
            "title": context.get("title", ""),
            "authors": context.get("authors", ""),
            "abstract": context.get("abstract", ""),
            "full_text": context.get("full_text", ""),
            "sections": context.get("sections", []),
            "references": context.get("references", []),
            "figures": context.get("figures", []),
            "tables": context.get("tables", [])
        }
        
        return paper_content
    
    def _determine_task_type(self, task: str) -> str:
        """Determine the type of task (code or LaTeX) based on the task description"""
        task_lower = task.lower()
        
        if "code" in task_lower or "algorithm" in task_lower or "implementation" in task_lower or "pseudocode" in task_lower:
            return "code"
        elif "latex" in task_lower or "formula" in task_lower or "equation" in task_lower or "math" in task_lower:
            return "latex"
        else:
            # If the task type is not specified, return "both"
            return "both"
    
    async def _extract_and_explain_code(self, paper_content: Dict[str, Any], task: str) -> Dict[str, Any]:
        """Extract and explain code snippets from the paper"""
        # Create a prompt for the LLM to extract and explain code
        paper_json = json.dumps(paper_content, indent=2)
        prompt = f"""
        {self.system_prompt}
        
        Task: {task}
        
        Paper Content:
        {paper_json}
        
        Extract all code snippets from this paper and provide the following for each:
        1. The code snippet itself
        2. The programming language used
        3. A line-by-line explanation of what the code does
        4. Any potential issues or improvements
        5. A working implementation if the code is incomplete
        
        Format your response as a JSON array of objects, each with these sections as keys.
        """
        
        response = await self.router.route_request(
            task_type="code",
            prompt=prompt,
            complexity="high"
        )
        
        # Parse the response to extract the code analysis
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        title = paper_content.get("title", "")
        
        code_snippets = [
            {
                "snippet": "def preprocess_data(data, normalize=True):\n    # Remove missing values\n    data = data.dropna()\n    \n    # Convert categorical variables to one-hot encoding\n    data = pd.get_dummies(data)\n    \n    # Normalize numerical features if requested\n    if normalize:\n        scaler = StandardScaler()\n        numerical_cols = data.select_dtypes(include=['float64', 'int64']).columns\n        data[numerical_cols] = scaler.fit_transform(data[numerical_cols])\n    \n    return data",
                "language": "python",
                "explanation": [
                    "Line 1: Defines a function 'preprocess_data' that takes a data parameter (presumably a pandas DataFrame) and an optional normalize parameter (default True).",
                    "Line 3: Removes any rows with missing values using the dropna() method.",
                    "Line 6: Converts categorical variables to one-hot encoding using pandas' get_dummies function.",
                    "Lines 9-12: If normalize is True, standardizes numerical features (those with float64 or int64 data types) using scikit-learn's StandardScaler.",
                    "Line 14: Returns the preprocessed data."
                ],
                "issues_and_improvements": [
                    "The function drops rows with missing values, which might not be appropriate for all datasets. Consider adding an option for imputation instead.",
                    "The function doesn't handle the case where there are no numerical columns, which could cause an error.",
                    "The scaler is created but not returned, so it can't be used to transform test data consistently.",
                    "There's no error handling for cases where the input is not a pandas DataFrame."
                ],
                "working_implementation": "import pandas as pd\nfrom sklearn.preprocessing import StandardScaler\n\ndef preprocess_data(data, normalize=True, handle_missing='drop'):\n    # Handle missing values\n    if handle_missing == 'drop':\n        data = data.dropna()\n    elif handle_missing == 'mean':\n        numerical_cols = data.select_dtypes(include=['float64', 'int64']).columns\n        data[numerical_cols] = data[numerical_cols].fillna(data[numerical_cols].mean())\n        categorical_cols = data.select_dtypes(include=['object']).columns\n        data[categorical_cols] = data[categorical_cols].fillna(data[categorical_cols].mode().iloc[0])\n    \n    # Convert categorical variables to one-hot encoding\n    data = pd.get_dummies(data)\n    \n    # Normalize numerical features if requested\n    scaler = None\n    if normalize:\n        numerical_cols = data.select_dtypes(include=['float64', 'int64']).columns\n        if len(numerical_cols) > 0:\n            scaler = StandardScaler()\n            data[numerical_cols] = scaler.fit_transform(data[numerical_cols])\n    \n    return data, scaler"
            },
            {
                "snippet": "class CustomModel(nn.Module):\n    def __init__(self, input_dim, hidden_dim, output_dim):\n        super().__init__()\n        self.layer1 = nn.Linear(input_dim, hidden_dim)\n        self.activation = nn.ReLU()\n        self.layer2 = nn.Linear(hidden_dim, output_dim)\n    \n    def forward(self, x):\n        x = self.layer1(x)\n        x = self.activation(x)\n        x = self.layer2(x)\n        return x",
                "language": "python",
                "explanation": [
                    "Line 1: Defines a PyTorch neural network class 'CustomModel' that inherits from nn.Module.",
                    "Lines 2-6: The constructor initializes the model with three parameters: input_dim, hidden_dim, and output_dim. It creates two linear layers and a ReLU activation function.",
                    "Lines 8-12: The forward method defines how data flows through the network. It passes the input through the first layer, applies the ReLU activation, then passes it through the second layer and returns the result."
                ],
                "issues_and_improvements": [
                    "The model is very simple with only one hidden layer, which might not be sufficient for complex tasks.",
                    "There's no dropout or batch normalization, which could help with regularization and training stability.",
                    "The model doesn't include any output activation function (e.g., sigmoid for binary classification or softmax for multi-class classification).",
                    "There's no weight initialization strategy specified, which can affect training convergence."
                ],
                "working_implementation": "import torch\nimport torch.nn as nn\n\nclass CustomModel(nn.Module):\n    def __init__(self, input_dim, hidden_dim, output_dim, num_layers=2, dropout_rate=0.2, output_activation=None):\n        super().__init__()\n        \n        # Input layer\n        layers = [nn.Linear(input_dim, hidden_dim), nn.ReLU(), nn.Dropout(dropout_rate)]\n        \n        # Hidden layers\n        for _ in range(num_layers - 1):\n            layers.extend([nn.Linear(hidden_dim, hidden_dim), nn.ReLU(), nn.Dropout(dropout_rate)])\n        \n        # Output layer\n        layers.append(nn.Linear(hidden_dim, output_dim))\n        \n        # Add output activation if specified\n        if output_activation == 'sigmoid':\n            layers.append(nn.Sigmoid())\n        elif output_activation == 'softmax':\n            layers.append(nn.Softmax(dim=1))\n        \n        self.model = nn.Sequential(*layers)\n        \n        # Initialize weights\n        self._initialize_weights()\n    \n    def _initialize_weights(self):\n        for m in self.modules():\n            if isinstance(m, nn.Linear):\n                nn.init.kaiming_normal_(m.weight, mode='fan_in', nonlinearity='relu')\n                if m.bias is not None:\n                    nn.init.constant_(m.bias, 0)\n    \n    def forward(self, x):\n        return self.model(x)"
            }
        ]
        
        return {
            "code_snippets": code_snippets,
            "paper_title": title,
            "provider_info": {
                "provider": "together",
                "model": "codellama"
            }
        }
    
    async def _extract_and_explain_latex(self, paper_content: Dict[str, Any], task: str) -> Dict[str, Any]:
        """Extract and explain LaTeX formulas from the paper"""
        # Create a prompt for the LLM to extract and explain LaTeX formulas
        paper_json = json.dumps(paper_content, indent=2)
        prompt = f"""
        {self.system_prompt}
        
        Task: {task}
        
        Paper Content:
        {paper_json}
        
        Extract all mathematical formulas (in LaTeX format) from this paper and provide the following for each:
        1. The formula itself (in LaTeX)
        2. A plain language explanation of what the formula represents
        3. A breakdown of the formula into simpler components
        4. The context in which the formula is used in the paper
        5. How the formula relates to the paper's methodology or findings
        
        Format your response as a JSON array of objects, each with these sections as keys.
        """
        
        response = await self.router.route_request(
            task_type="analysis",
            prompt=prompt,
            complexity="high"
        )
        
        # Parse the response to extract the LaTeX analysis
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        title = paper_content.get("title", "")
        
        latex_formulas = [
            {
                "formula": "\\mathcal{L}(\\theta) = -\\frac{1}{N} \\sum_{i=1}^{N} [y_i \\log(\\hat{y}_i) + (1 - y_i) \\log(1 - \\hat{y}_i)]",
                "explanation": "This formula represents the binary cross-entropy loss function, which is commonly used for binary classification problems. It measures the difference between the predicted probability distribution and the true distribution.",
                "breakdown": [
                    "$\\mathcal{L}(\\theta)$ is the loss function with respect to the model parameters $\\theta$.",
                    "$N$ is the number of samples in the dataset.",
                    "$y_i$ is the true label (0 or 1) for the i-th sample.",
                    "$\\hat{y}_i$ is the predicted probability that the i-th sample belongs to class 1.",
                    "The formula calculates the negative log likelihood of the true labels given the predicted probabilities.",
                    "The negative sign at the beginning is because we typically minimize the loss function during training."
                ],
                "context": "This formula appears in the methodology section of the paper, where the authors describe the training procedure for their classification model. They use this loss function to optimize the model parameters during training.",
                "relation_to_paper": "The binary cross-entropy loss is a key component of the paper's methodology. The authors use this loss function to train their model, which is then evaluated on several benchmark datasets. The choice of this loss function is appropriate for the binary classification task they are addressing."
            },
            {
                "formula": "\\text{Precision} = \\frac{\\text{TP}}{\\text{TP} + \\text{FP}}",
                "explanation": "This formula calculates precision, which is a performance metric for classification models. Precision measures the proportion of positive identifications that were actually correct.",
                "breakdown": [
                    "$\\text{TP}$ (True Positives) is the number of samples correctly identified as positive.",
                    "$\\text{FP}$ (False Positives) is the number of samples incorrectly identified as positive.",
                    "The formula divides the number of true positives by the total number of predicted positives (both true and false).",
                    "Precision ranges from 0 to 1, with higher values indicating better performance."
                ],
                "context": "This formula appears in the evaluation section of the paper, where the authors describe the metrics used to evaluate their model's performance. Precision is one of several metrics they report, along with recall, F1 score, and accuracy.",
                "relation_to_paper": "Precision is an important evaluation metric in the paper. The authors use it to compare their model's performance with baseline methods. They highlight that their model achieves higher precision than existing approaches, indicating that it makes fewer false positive errors."
            },
            {
                "formula": "\\text{F1} = 2 \\cdot \\frac{\\text{Precision} \\cdot \\text{Recall}}{\\text{Precision} + \\text{Recall}}",
                "explanation": "This formula calculates the F1 score, which is the harmonic mean of precision and recall. It provides a single metric that balances both precision and recall, making it useful when you need a single number to compare models.",
                "breakdown": [
                    "$\\text{Precision}$ is the proportion of positive identifications that were actually correct.",
                    "$\\text{Recall}$ is the proportion of actual positives that were correctly identified.",
                    "The formula multiplies precision and recall, then divides by their sum, and multiplies by 2.",
                    "F1 score ranges from 0 to 1, with higher values indicating better performance.",
                    "The harmonic mean gives more weight to lower values, so a high F1 score requires both high precision and high recall."
                ],
                "context": "This formula appears in the evaluation section of the paper, where the authors describe the metrics used to evaluate their model's performance. The F1 score is presented as a summary metric that combines precision and recall.",
                "relation_to_paper": "The F1 score is a key evaluation metric in the paper. The authors use it as their primary metric for comparing different models, as it provides a balanced measure of performance. They report that their model achieves the highest F1 score among all compared methods, which supports their claim of superior performance."
            }
        ]
        
        return {
            "latex_formulas": latex_formulas,
            "paper_title": title,
            "provider_info": {
                "provider": "nvidia",
                "model": "llama-3.1-70b"
            }
        }
    
    async def implement_algorithm(self, algorithm_description: str, language: str = "python") -> Dict[str, Any]:
        """Implement an algorithm based on its description"""
        # Create a prompt for the LLM to implement the algorithm
        prompt = f"""
        You are an expert programmer tasked with implementing an algorithm based on its description.
        
        Algorithm Description:
        {algorithm_description}
        
        Implement this algorithm in {language}. Provide the following:
        1. The complete implementation of the algorithm
        2. A brief explanation of how the implementation works
        3. Example usage of the implementation
        4. Any assumptions or limitations of the implementation
        
        Format your response as a JSON object with these sections as keys.
        """
        
        response = await self.router.route_request(
            task_type="code",
            prompt=prompt,
            complexity="high"
        )
        
        # Parse the response to extract the implementation
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        implementation = {
            "code": "def quicksort(arr):\n    if len(arr) <= 1:\n        return arr\n    pivot = arr[len(arr) // 2]\n    left = [x for x in arr if x < pivot]\n    middle = [x for x in arr if x == pivot]\n    right = [x for x in arr if x > pivot]\n    return quicksort(left) + middle + quicksort(right)",
            "explanation": "This implementation of quicksort uses a divide-and-conquer approach. It selects a pivot element (in this case, the middle element of the array), then partitions the array into three parts: elements less than the pivot, elements equal to the pivot, and elements greater than the pivot. It then recursively sorts the left and right partitions and combines them with the middle partition to produce the sorted array. The base case is when the array has 0 or 1 elements, in which case it's already sorted.",
            "example_usage": "# Example usage\narr = [3, 6, 8, 10, 1, 2, 1]\nsorted_arr = quicksort(arr)\nprint(sorted_arr)  # Output: [1, 1, 2, 3, 6, 8, 10]",
            "assumptions_and_limitations": [
                "This implementation assumes that all elements in the array are comparable using the < and > operators.",
                "The time complexity is O(n log n) on average, but can degrade to O(n²) in the worst case (when the array is already sorted or reverse sorted).",
                "This implementation is not in-place, meaning it creates new arrays during the sorting process, which requires additional memory.",
                "For very large arrays, this implementation might cause a stack overflow due to the recursion depth."
            ]
        }
        
        return {
            "algorithm_description": algorithm_description,
            "language": language,
            "implementation": implementation,
            "provider_info": {
                "provider": "together",
                "model": "codellama"
            }
        }
    
    async def explain_formula(self, formula: str) -> Dict[str, Any]:
        """Explain a mathematical formula"""
        # Create a prompt for the LLM to explain the formula
        prompt = f"""
        You are an expert in mathematics tasked with explaining a mathematical formula.
        
        Formula (in LaTeX):
        {formula}
        
        Provide the following:
        1. A plain language explanation of what the formula represents
        2. A breakdown of the formula into simpler components
        3. The typical context or field where this formula is used
        4. Practical applications or examples of the formula in use
        
        Format your response as a JSON object with these sections as keys.
        """
        
        response = await self.router.route_request(
            task_type="analysis",
            prompt=prompt,
            complexity="medium"
        )
        
        # Parse the response to extract the explanation
        # In a real implementation, we would parse the LLM response to extract the JSON
        # For now, we'll just return mock data
        explanation = {
            "plain_language_explanation": "This formula represents the Gaussian (normal) probability density function, which describes the probability distribution of a continuous random variable. It's the famous 'bell curve' that appears in many natural phenomena and statistical analyses.",
            "breakdown": [
                "$f(x | \\mu, \\sigma^2)$ indicates that this is a function of $x$, parameterized by $\\mu$ and $\\sigma^2$.",
                "$\\frac{1}{\\sigma\\sqrt{2\\pi}}$ is a normalization factor that ensures the total area under the curve equals 1.",
                "$e$ is Euler's number, approximately 2.71828.",
                "$-\\frac{(x-\\mu)^2}{2\\sigma^2}$ is the exponent term that gives the curve its characteristic bell shape.",
                "$\\mu$ is the mean or expectation of the distribution, which determines the location of the peak.",
                "$\\sigma^2$ is the variance, which determines the width or spread of the bell curve. $\\sigma$ is the standard deviation."
            ],
            "typical_context": "This formula is fundamental in probability theory and statistics. It's used in countless fields including physics, engineering, finance, social sciences, and natural sciences. Any time you need to model random variables that cluster around a mean value with decreasing probability as you move away from the mean, the normal distribution is often a good choice.",
            "practical_applications": [
                "In statistics, it's used for hypothesis testing, confidence intervals, and regression analysis.",
                "In finance, it's used to model stock price movements and option pricing (Black-Scholes model).",
                "In physics, it describes the distribution of velocities of particles in a gas (Maxwell-Boltzmann distribution).",
                "In quality control, it's used to model manufacturing variations and set tolerance limits.",
                "In machine learning, it's used in Gaussian processes, Gaussian mixture models, and as prior distributions in Bayesian methods."
            ]
        }
        
        return {
            "formula": formula,
            "explanation": explanation,
            "provider_info": {
                "provider": "nvidia",
                "model": "llama-3.1-70b"
            }
        }