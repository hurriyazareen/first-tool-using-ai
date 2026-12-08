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
# This is the local code the AI is allowed to run.
# ---------------------------------------------------------
def get_product_price(product_name: str):
    """
    Looks up the price of a product in a local JSON file.
    """
    try:
        with open('products.json', 'r') as file:
            products = json.load(file)
            
        # Convert to lowercase to make matching easier
        product_name = product_name.lower()
        
        if product_name in products:
            return json.dumps({"product": product_name, "price": products[product_name]})
        else:
            return json.dumps({"error": f"Product '{product_name}' not found in database."})
            
    except Exception as e:
        return json.dumps({"error": str(e)})

# ---------------------------------------------------------
# STEP 2: DESCRIBE THE TOOL TO THE AI
# This tells the AI what the function does and how to use it.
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

    # Loop 1: Send the user prompt to the AI
    response = client.chat.completions.create(
        model="gpt-4o-mini", # or gpt-3.5-turbo
        messages=messages,
        tools=tools,
    )

    response_message = response.choices[0].message

    # Check if the AI decided it needs to use a tool
    if response_message.tool_calls:
        print("--- AI decided to use a tool! ---")
        # Add the AI's tool request to the message history
        messages.append(response_message) 

        # Loop through the tools the AI wants to run (it might want to run multiple)
        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            print(f"AI is calling: {function_name} with arguments {function_args}")

            # Execute the actual local Python function
            if function_name == "get_product_price":
                function_response = get_product_price(
                    product_name=function_args.get("product_name")
                )

            # Add the result of the function back to the message history
            messages.append(
                {
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": function_response,
                }
            )

        # Loop 2: Send the tool results back to the AI so it can generate the final answer
        print("\n--- Sending tool results back to AI for final answer... ---")
        second_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
        )
        
        print(f"\nAI: {second_response.choices[0].message.content}")

    else:
        # If the AI didn't use a tool, just print its response
        print(f"AI: {response_message.content}")

if __name__ == "__main__":
    run_chat()