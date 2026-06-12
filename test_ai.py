import ollama

def test_python_response():

    response = ollama.chat(
        model='llama3',
        messages=[
            {
                'role': 'user',
                'content': 'What is Python?'
            }
        ]
    )

    answer = response['message']['content']

    assert "programming" in answer.lower()