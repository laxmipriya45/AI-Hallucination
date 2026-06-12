import pandas as pd
import ollama

# Read Excel
df = pd.read_excel("Questions.xlsx")

# Empty list to store answers
answers = []

# Loop questions
for question in df["questions"]:

    response = ollama.chat(
        model='llama3',
        messages=[
            {
                'role': 'user',
                'content': f'Answer in 2 short lines: {question}'
            }
        ]
    )

    answer = response['message']['content']

    answers.append(answer)

    print("Done:", question)

# Add answers column
df["answers"] = answers

# Save new Excel
df.to_excel("AI_Answers.xlsx", index=False)

print("Excel file saved successfully!")


# Saves AI answers into AI_Answers.xlsx
# Otherwise answers only appear in terminal and are lost.