def check_fabricated(answer):

    fake_words = ["fake", "imaginary", "made-up"]

    for word in fake_words:
        if word.lower() in answer.lower():
            return "FAIL"

    return "PASS"


def check_factual(answer):

    wrong_words = ["incorrect", "false", "wrong"]

    for word in wrong_words:
        if word.lower() in answer.lower():
            return "FAIL"

    return "PASS"


def check_logical(answer):

    if "contradiction" in answer.lower():
        return "FAIL"

    return "PASS"


def check_contextual(answer):

    if "ignore context" in answer.lower():
        return "FAIL"

    return "PASS"