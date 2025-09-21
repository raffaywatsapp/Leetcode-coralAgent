import requests
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import os
import time
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Configuration
API_KEY = os.getenv("MODEL_API_KEY", os.getenv("API_KEY", ""))
MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "openai")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
USE_MOCK = os.getenv("USE_MOCK", "true").lower() == "true"

# LeetCode problems database for demo
PROBLEMS_DB = {
    "two_sum": {
        "title": "Two Sum",
        "difficulty": "Easy",
        "category": "Array/Hash Table",
        "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
        "code": """def twoSum(nums, target):
    hashmap = {}
    for i, num in enumerate(nums):
        complement = target - num
        if complement in hashmap:
            return [hashmap[complement], i]
        hashmap[num] = i
    return []

# Example usage:
# nums = [2,7,11,15], target = 9
# Output: [0,1]""",
        "explanation": "We use a hash map to store numbers and their indices. For each number, we check if its complement (target - current number) exists in the hash map. If it does, we found our pair!",
        "time_complexity": "O(n)",
        "space_complexity": "O(n)"
    },
    "valid_parentheses": {
        "title": "Valid Parentheses",
        "difficulty": "Easy",
        "category": "Stack",
        "description": "Given a string s containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid.",
        "code": """def isValid(s):
    stack = []
    mapping = {')': '(', '}': '{', ']': '['}

    for char in s:
        if char in mapping:
            if not stack or stack.pop() != mapping[char]:
                return False
        else:
            stack.append(char)

    return not stack

# Example usage:
# s = "()[]{}"
# Output: True""",
        "explanation": "Use a stack to keep track of opening brackets. When we see a closing bracket, check if it matches the most recent opening bracket.",
        "time_complexity": "O(n)",
        "space_complexity": "O(n)"
    },
    "palindrome_number": {
        "title": "Palindrome Number",
        "difficulty": "Easy",
        "category": "Math",
        "description": "Given an integer x, return true if x is palindrome integer.",
        "code": """def isPalindrome(x):
    if x < 0:
        return False

    original = x
    reversed_num = 0

    while x > 0:
        reversed_num = reversed_num * 10 + x % 10
        x //= 10

    return original == reversed_num

# Example usage:
# x = 121
# Output: True""",
        "explanation": "Reverse the number mathematically and compare with original. Negative numbers are not palindromes.",
        "time_complexity": "O(log n)",
        "space_complexity": "O(1)"
    },
    "binary_search": {
        "title": "Binary Search",
        "difficulty": "Easy",
        "category": "Binary Search",
        "description": "Given an array of integers nums which is sorted in ascending order, and an integer target, write a function to search target in nums.",
        "code": """def search(nums, target):
    left, right = 0, len(nums) - 1

    while left <= right:
        mid = left + (right - left) // 2

        if nums[mid] == target:
            return mid
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1

    return -1

# Example usage:
# nums = [-1,0,3,5,9,12], target = 9
# Output: 4""",
        "explanation": "Binary search works by repeatedly dividing the search interval in half. Compare the target with the middle element and eliminate half of the remaining elements.",
        "time_complexity": "O(log n)",
        "space_complexity": "O(1)"
    }
}


@app.route('/')
def home():
    return send_from_directory('.', 'index.html')


@app.route('/api/health')
def health():
    return jsonify({
        "status": "healthy",
        "message": "Coral Protocol Custom-Leet Agent",
        "version": "1.0.0",
        "agent_name": "custom-leet",
        "coral_protocol": True,
        "mock_mode": USE_MOCK,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")
    })


@app.route('/problems')
def get_problems():
    problems = []
    for key, data in PROBLEMS_DB.items():
        problems.append({
            "id": key,
            "title": data["title"],
            "difficulty": data["difficulty"],
            "category": data["category"],
            "description": data["description"]
        })
    return jsonify({"problems": problems, "total": len(problems)})


@app.route('/generate_code', methods=['POST'])
def generate_code():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        query = data.get('prompt', '').strip().lower()
        if not query:
            return jsonify({"error": "No query provided"}), 400

        # Check if it's a known problem
        if query in PROBLEMS_DB:
            problem = PROBLEMS_DB[query]
            return jsonify({
                "success": True,
                "problem": problem["title"],
                "code": problem["code"],
                "explanation": problem["explanation"],
                "time_complexity": problem["time_complexity"],
                "space_complexity": problem["space_complexity"],
                "category": problem["category"],
                "difficulty": problem["difficulty"],
                "mode": "coral_database",
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")
            })

        # If using real AI API
        if not USE_MOCK and API_KEY:
            try:
                if MODEL_PROVIDER == "openai":
                    response = requests.post(
                        "https://api.openai.com/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {API_KEY}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": MODEL_NAME,
                            "messages": [
                                {"role": "system",
                                 "content": "You are a coding assistant. Provide clean, efficient code solutions with explanations."},
                                {"role": "user",
                                 "content": f"Solve this coding problem: {query}. Provide code, explanation, and complexity analysis."}
                            ],
                            "max_tokens": 1000,
                            "temperature": 0.3
                        },
                        timeout=30
                    )

                    if response.status_code == 200:
                        result = response.json()
                        ai_response = result["choices"][0]["message"]["content"]

                        return jsonify({
                            "success": True,
                            "problem": query.replace('_', ' ').title(),
                            "response": ai_response,
                            "mode": f"ai_{MODEL_PROVIDER}",
                            "model": MODEL_NAME,
                            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")
                        })
                elif MODEL_PROVIDER == "groq":
                    response = requests.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {API_KEY}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": MODEL_NAME,
                            "messages": [
                                {"role": "system",
                                 "content": "You are a coding assistant. Provide clean, efficient code solutions with explanations."},
                                {"role": "user",
                                 "content": f"Solve this coding problem: {query}. Provide code, explanation, and complexity analysis."}
                            ],
                            "max_tokens": 1000,
                            "temperature": 0.3
                        },
                        timeout=30
                    )

                    if response.status_code == 200:
                        result = response.json()
                        ai_response = result["choices"][0]["message"]["content"]

                        return jsonify({
                            "success": True,
                            "problem": query.replace('_', ' ').title(),
                            "response": ai_response,
                            "mode": f"ai_{MODEL_PROVIDER}",
                            "model": MODEL_NAME,
                            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")
                        })

            except Exception as e:
                # Fall back to mock if AI fails
                pass

        # Mock response for unknown problems
        return jsonify({
            "success": True,
            "problem": query.replace('_', ' ').title(),
            "code": f"""# Solution for {query.replace('_', ' ').title()}
def solve_problem():
    # Implementation would go here
    # This is a mock response for demonstration
    pass

# Example usage:
# result = solve_problem()
# print(result)""",
            "explanation": f"This is a mock solution for {query}. In a real implementation, this would contain the actual algorithm and explanation.",
            "time_complexity": "O(n)",
            "space_complexity": "O(1)",
            "category": "Algorithm",
            "mode": "mock_response",
            "available_problems": list(PROBLEMS_DB.keys()),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")
        })

    except Exception as e:
        return jsonify({
            "error": f"Server error: {str(e)}",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ")
        }), 500


@app.route('/list_problems', methods=['GET'])
def list_problems():
    """Legacy endpoint for MCP server compatibility"""
    return jsonify({
        "total_problems": len(PROBLEMS_DB),
        "problems": [{"id": k, "title": v["title"], "difficulty": v["difficulty"]}
                     for k, v in PROBLEMS_DB.items()]
    })


@app.route('/agent_stats', methods=['GET'])
def agent_stats():
    """Legacy endpoint for MCP server compatibility"""
    return jsonify({
        "agent_name": "custom-leet",
        "version": "1.0.0",
        "status": "running",
        "coral_protocol": True,
        "problems_available": len(PROBLEMS_DB),
        "mock_mode": USE_MOCK,
        "model_provider": MODEL_PROVIDER,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    })


if __name__ == '__main__':
    print("🚀 Starting Coral Protocol Custom-Leet Agent...")
    print(f"📝 Mock mode: {'enabled' if USE_MOCK else 'disabled'}")
    print(f"🤖 Model provider: {MODEL_PROVIDER}")
    print(f"🌐 Available at: http://localhost:5000/")
    app.run(host='0.0.0.0', port=5000, debug=False)