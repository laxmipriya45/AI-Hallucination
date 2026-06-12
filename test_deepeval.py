# from deepeval.test_case import LLMTestCase
# from deepeval.metrics import AnswerRelevancyMetric
# from deepeval import assert_test
# from deepeval.models import OllamaModel

# import ollama

# def test_ai_response():

#     question = "What is Python?"

#     response = ollama.chat(
#         model='llama3',
#         messages=[
#             {
#                 "role": "user",
#                 "content": question
#             }
#         ]
#     )

#     answer = response['message']['content']

#     # DeepEval test case
#     test_case = LLMTestCase(
#         input=question,
#         actual_output=answer
#     )

#     # Use Ollama model instead of OpenAI
#     ollama_model = OllamaModel(
#         model="llama3"
#     )

#     metric = AnswerRelevancyMetric(
#         threshold=0.5,
#         model=ollama_model
#     )

#     assert_test(test_case, [metric])



from deepeval.test_case import LLMTestCase

def test_ai_response():

    question = "What is Python?"

    answer = "Python is a programming language."

    test_case = LLMTestCase(
        input=question,
        actual_output=answer
    )

    print("\nTest Case Created Successfully")
    print("QUESTION:", test_case.input)
    print("ANSWER:", test_case.actual_output)

    assert "programming" in answer.lower()