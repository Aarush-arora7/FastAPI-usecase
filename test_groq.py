from groq import Groq

client = Groq()
customer_message = input("Enter your support message: ")
response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
    {
        "role": "system",
        "content": (
            "You are a customer support assistant. "
            "Be polite and concise. Do not invent order details. "
            "If you need more information, ask the customer."
        )
    },
    {
        "role": "user",
        "content": customer_message
    }
]
)

print(response.choices[0].message.content)