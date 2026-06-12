# import pandas as pd
# import ollama

# # Read Excel file
# df = pd.read_excel("Questions.xlsx")

# # Loop through each question
# for question in df["questions"]:

#     # Send question to Ollama
#     response = ollama.chat(
#         model='llama3',
#         messages=[
#             {
#                 'role': 'user',
#                 'content': question
#             }
#         ]
#     )

#     # Get AI answer
#     answer = response['message']['content']

#     # Print output
#     print("QUESTION:", question)
#     print("ANSWER:", answer)
#     print("-" * 50)


import pandas as pd
import ollama

df = pd.read_excel("Questions.xlsx")

for question in df["questions"]:

    response = ollama.chat(
        model='llama3',
        messages=[
            {
                'role': 'user',
                'content': f'Answer in only 2 short lines: {question}'
            }
        ]
    )

    answer = response['message']['content']

    print("QUESTION:", question)
    print("ANSWER:", answer)
    print("-" * 50)

# Sends questions to Ollama AI
# Gets AI response
# This is the AI communication logic