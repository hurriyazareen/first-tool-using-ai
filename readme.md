# My First Tool-Using AI

This is a simple Python script demonstrating how to give an AI model (like GPT-4o-mini) access to a "tool" (a local function). In this example, the AI acts as a customer service bot that looks up product prices from a local JSON file.

## How to Run
1. Install the OpenAI library: `pip install openai`
2. Set your OpenAI API key in your environment variables (`OPENAI_API_KEY`).
3. Run the script: `python app.py`

## Explaining the Tool-Use Loop

Here is a step-by-step breakdown of how the AI interacts with the tool in this script:

1. **The Setup:** We define a local Python function called `get_product_price()`. This function reads a local file (`products.json`) and returns the price of an item.
2. **The Description:** We create a `tools` JSON schema. This tells the AI: *"Hey, there is a tool called `get_product_price`. If a user asks for a price, you can use it, but you must provide a `product_name`."*
3. **The User Prompt:** The user asks, *"How much does the mechanical keyboard and the red shirt cost?"*
4. **The AI's Decision:** The script sends the user prompt and the tool schema to the AI. The AI realizes it doesn't know the live prices, so it pauses text generation and returns a `tool_calls` object. It asks the script to run `get_product_price` twice (once for the keyboard, once for the shirt).
5. **Execution:** The Python script receives this request, runs the `get_product_price()` function, reads the JSON file, and gets the real prices ($89.99 and $20.00).
6. **Sending Results Back:** The script packages these results into a `role: tool` message and sends them back to the AI.
7. **Final Answer:** The AI receives the real prices and finally generates a natural language response to the user: *"The mechanical keyboard costs $89.99 and the red shirt costs $20.00."*# My First Tool-Using AI

This is a simple Python script demonstrating how to give an AI model (like GPT-4o-mini) access to a "tool" (a local function). In this example, the AI acts as a customer service bot that looks up product prices from a local JSON file.

## How to Run
1. Install the OpenAI library: `pip install openai`
2. Set your OpenAI API key in your environment variables (`OPENAI_API_KEY`).
3. Run the script: `python app.py`

## Explaining the Tool-Use Loop

Here is a step-by-step breakdown of how the AI interacts with the tool in this script:

1. **The Setup:** We define a local Python function called `get_product_price()`. This function reads a local file (`products.json`) and returns the price of an item.
2. **The Description:** We create a `tools` JSON schema. This tells the AI: *"Hey, there is a tool called `get_product_price`. If a user asks for a price, you can use it, but you must provide a `product_name`."*
3. **The User Prompt:** The user asks, *"How much does the mechanical keyboard and the red shirt cost?"*
4. **The AI's Decision:** The script sends the user prompt and the tool schema to the AI. The AI realizes it doesn't know the live prices, so it pauses text generation and returns a `tool_calls` object. It asks the script to run `get_product_price` twice (once for the keyboard, once for the shirt).
5. **Execution:** The Python script receives this request, runs the `get_product_price()` function, reads the JSON file, and gets the real prices ($89.99 and $20.00).
6. **Sending Results Back:** The script packages these results into a `role: tool` message and sends them back to the AI.
7. **Final Answer:** The AI receives the real prices and finally generates a natural language response to the user: *"The mechanical keyboard costs $89.99 and the red shirt costs $20.00."