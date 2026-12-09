import json
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load the .env file
load_dotenv()

# Initialize the client
client = OpenAI()

# ---------------------------------------------------------
# STEP 1: DEFINE THE TOOL (The Function)
# ---------------------------------------------------------
def get_product_price(product_name: str):
    """
    Looks up the price of a product in a local JSON file.
    """
    try:
        with open('products.json', 'r') as file:
            products = json.load(file)
            
        product_name = product_name.lower()
        
        if product_name in products:
            return json.dumps({"product": product_name, "price": products[product_name]})
        else:
            return json.dumps({"error": f"Product '{product_name}' not found in database."})
            
    except Exception as e:
        return json.dumps({"error": str(e)})

# ---------------------------------------------------------
# STEP 2: DESCRIBE THE TOOL TO THE AI
# ---------------------------------------------------------
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_product_price",
            "description": "Get the current price of a product from the local database",
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "The exact name of the product (e.g., 'red shirt', 'wireless mouse')",
                    },
                },
                "required": ["product_name"],
            },
        },
    }
]

# ---------------------------------------------------------
# STEP 3: THE TOOL-USE LOOP
# ---------------------------------------------------------
def run_chat():
    messages = [
        {"role": "system", "content": "You are a helpful customer service bot. Use the tools provided to answer questions accurately."},
        {"role": "user", "content": "How much does the mechanical keyboard and the red shirt cost?"}
    ]

    print(f"User: {messages[-1]['content']}\n")

    try:
        # Loop 1: Send the user prompt to the AI
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
        )
        response_message = response.choices[0].message

    except Exception as e:
        # IF YOU RUN OUT OF CREDITS, THIS CATCHES THE ERROR AND USES MOCK DATA
        print("--- 🚨 API ERROR DETECTED (No Credits). Switching to Mock Mode to prove the loop works... ---\n")
        
        # We create a fake response that looks exactly like what OpenAI would send
        class MockFunction:
            def __init__(self, name, arguments):
                self.name = name
                self.arguments = arguments
                
        class MockToolCall:
            def __init__(self, id, function):
                self.id = id
                self.function = function

        class MockMessage:
            def __init__(self):
                self.tool_calls = [
                    MockToolCall("call_1", MockFunction("get_product_price", json.dumps({"product_name": "mechanical keyboard"}))),
                    MockToolCall("call_2", MockFunction("get_product_price", json.dumps({"product_name": "red shirt"})))
                ]
                self.role = "assistant"
                self.content = None
        
        response_message = MockMessage()

    # Check if the AI decided it needs to use a tool
    if response_message.tool_calls:
        print("--- AI decided to use a tool! ---")
        messages.append(response_message) 

        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            print(f"AI is calling: {function_name} with arguments {function_args}")

            if function_name == "get_product_price":
                function_response = get_product_price(
                    product_name=function_args.get("product_name")
                )

            messages.append(
                {
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": function_response,
                }
            )

        print("\n--- Sending tool results back to AI for final answer... ---")
        
        try:
            # Loop 2: Send the tool results back to the AI
            second_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
            )
            print(f"\nAI: {second_response.choices[0].message.content}")
            
        except Exception:
            # Mock final answer if still no credits
            print("\nAI (Mock Response): The mechanical keyboard costs $89.99 and the red shirt costs $20.00.")

    else:
        print(f"AI: {response_message.content}")

if __name__ == "__main__":
    run_chat()
