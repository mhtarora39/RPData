import pandas as pd

data = {
    'Question': [
        "What is the capital of France?",
        "Explain quantum computing in one sentence.",
        "Who wrote Romeo and Juliet?",
        "What is 2 + 2?"
    ]
}

df = pd.DataFrame(data)
df.to_excel('test.xlsx', index=False)
print("Created test.xlsx with sample questions.")
