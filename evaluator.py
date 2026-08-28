import json
import os
from pathlib import Path

import anthropic
import chromadb
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')


def get_api_key():
    api_key = os.getenv('ANTHROPIC_API_KEY', '').strip()
    if not api_key or api_key == 'your_api_key_here':
        raise RuntimeError(
            'Missing or placeholder ANTHROPIC_API_KEY. '
            'Set a valid key in .env or your shell environment.'
        )
    return api_key


def load_agent():
    client = chromadb.PersistentClient(path=str(BASE_DIR / 'data' / 'vectordb'))
    collection = client.get_collection('eps_knowledge')
    ai = anthropic.Anthropic(api_key=get_api_key())
    return collection, ai


def ask_eps(question, collection, ai):
    results = collection.query(query_texts=[question], n_results=4)
    context_parts = []
    for i, document in enumerate(results['documents'][0]):
        metadata = results['metadatas'][0][i]
        context_parts.append(
            f"[Source: {metadata['source_url']}]\n{document}"
        )
    context = '\n\n'.join(context_parts)

    message = ai.messages.create(
        model='claude-sonnet-4-6',
        max_tokens=400,
        messages=[{
            'role': 'user',
            'content': f'''You are a helpful assistant for Everett Public Schools.
Answer using ONLY the information in the context below.
Do not guess or add information that is not in the context.

CONTEXT:
{context}

QUESTION: {question}''',
        }],
    )
    return ''.join(
        block.text for block in message.content if hasattr(block, 'text')
    ).strip()


def evaluate_tests():
    with open(BASE_DIR / 'test_questions.json', encoding='utf-8') as file:
        tests = json.load(file)

    collection, ai = load_agent()
    evaluation_results = []

    for test in tests:
        print(f"Testing {test['id']}/{len(tests)}: {test['question'][:50]}...")
        answer = ask_eps(test['question'], collection, ai)
        answer_lower = answer.lower()
        keywords_found = {
            keyword: keyword.lower() in answer_lower
            for keyword in test['expected_keywords']
        }
        passed = all(keywords_found.values())
        evaluation_results.append({
            'id': test['id'],
            'category': test['category'],
            'question': test['question'],
            'source_page': test['source_page'],
            'passed': passed,
            'keywords_found': keywords_found,
            'answer': answer,
        })

    total = len(evaluation_results)
    passed_count = sum(result['passed'] for result in evaluation_results)
    accuracy = passed_count / total * 100 if total else 0
    print(f'\nOverall Accuracy: {passed_count}/{total} = {accuracy:.0f}%')

    category_scores = {}
    for category in sorted({result['category'] for result in evaluation_results}):
        category_results = [
            result for result in evaluation_results
            if result['category'] == category
        ]
        category_passed = sum(result['passed'] for result in category_results)
        category_scores[category] = {
            'passed': category_passed,
            'total': len(category_results),
            'accuracy': category_passed / len(category_results) * 100,
        }
        print(f"  {category}: {category_passed}/{len(category_results)}")

    output = {
        'accuracy': accuracy,
        'passed': passed_count,
        'total': total,
        'category_scores': category_scores,
        'results': evaluation_results,
    }
    with open(BASE_DIR / 'eval_results.json', 'w', encoding='utf-8') as file:
        json.dump(output, file, indent=2)
    print(f'\nSaved results to {BASE_DIR / "eval_results.json"}')


if __name__ == '__main__':
    try:
        evaluate_tests()
    except (RuntimeError, FileNotFoundError, ValueError) as error:
        raise SystemExit(f'Configuration or data error: {error}') from error
