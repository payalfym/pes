import json
from tqdm import tqdm
from rag_pipeline import ask_question

# Load test dataset
with open("rag_test_cases.json", "r", encoding="utf-8") as f:
    test_data = json.load(f)

correct = 0
total = len(test_data)

print("\nEvaluating RAG Responses:")
for item in tqdm(test_data):
    query = item["question"]
    expected_keywords = [kw.lower() for kw in item["expected_keywords"]]
    answer = ask_question(query).lower()

    # Check if all expected keywords are present
    if all(keyword in answer for keyword in expected_keywords):
        correct += 1
    else:
        print(f"\n❌ FAIL | Query: {query}\nAnswer: {answer}\n")

accuracy = (correct / total) * 100
print(f"\n✅ RAG Chatbot Accuracy: {accuracy:.2f}% ({correct}/{total} correct)")
