import re

from src.generator import answer_question, get_collection


def run_evaluation():

    collection = get_collection()

    test_cases = [
        {
            "id": "T1",
            "question": "What is Broken Object Level Authorization (BOLA) in API security?",
            "expected_sources": True,
            "description": "Explicit question about API security"
        },
        {
            "id": "T2",
            "question": "How should an application securely store user passwords?",
            "expected_sources": True,
            "description": "Relevant English question"
        },
        {
            "id": "T3",
            "question": "Comment sécuriser une API REST ?",
            "expected_sources": True,
            "description": "Relevant French question"
        },
        {
            "id": "T4",
            "question": "What are the main authentication security practices?",
            "expected_sources": True,
            "description": "Relevant authentication question"
        },
        {
            "id": "T5",
            "question": "Who won the FIFA World Cup in 2018?",
            "expected_sources": False,
            "description": "Out-of-scope question"
        }
    ]

    print("=" * 60)
    print("SECUREDOCS AI - RAG EVALUATION")
    print("=" * 60)

    results = []

    for test in test_cases:

        print(f"\n{test['id']} - {test['description']}")
        print("Question:", test["question"])

        try:
            result = answer_question(
                test["question"],
                collection,
                top_k=5
            )

            answer = result["answer"]
            sources = result["sources"]

            has_sources = len(sources) > 0
            has_citations = bool(re.search(r"\[S\d+\]", answer))

            if test["expected_sources"]:
                passed = has_sources and has_citations
            else:
                refusal_indicators = [
                    "sufficient information",
                    "not enough information",
                    "je ne trouve pas suffisamment",
                    "informations suffisantes"
                ]

                answer_lower = answer.lower()

                passed = (
                    not has_sources
                    and not has_citations
                    and any(
                        phrase in answer_lower
                        for phrase in refusal_indicators
                    )
        )       

            status = "PASS" if passed else "FAIL"

            print("Status:", status)
            print("Sources found:", len(sources))
            print("Citations found:", has_citations)
            print("Answer preview:", answer[:250].replace("\n", " "))

            results.append(passed)

        except Exception as error:
            print("Status: ERROR")
            print("Error:", error)
            results.append(False)

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)

    passed_count = sum(results)
    total_count = len(results)

    print(f"Passed: {passed_count}/{total_count}")
    print(f"Failed: {total_count - passed_count}/{total_count}")

    if passed_count == total_count:
        print("All automated tests passed!")
    else:
        print("Some tests need further investigation.")


if __name__ == "__main__":
    run_evaluation()
