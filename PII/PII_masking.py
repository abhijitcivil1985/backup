
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer import PatternRecognizer
from presidio_analyzer.predefined_recognizers import (
    EmailRecognizer,
    PhoneRecognizer,
    SpacyRecognizer,
    IpRecognizer
)
from presidio_analyzer import AnalyzerEngine, RecognizerResult
from presidio_anonymizer import AnonymizerEngine
import openai

# OpenAI API Key (replace with your key)
OPENAI_API_KEY = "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"
openai.api_key = OPENAI_API_KEY


pii_entities = [
    # Basic Identifiers
    "Name","Email","Phone number","IP Address"
]

analyzer = AnalyzerEngine()

# Add predefined recognizers
email_recognizer = EmailRecognizer()
phone_recognizer = PhoneRecognizer()
spacy_recognizer = SpacyRecognizer()
ip_recognizer = IpRecognizer()

analyzer.registry.add_recognizer(email_recognizer)
analyzer.registry.add_recognizer(phone_recognizer)
analyzer.registry.add_recognizer(spacy_recognizer)
analyzer.registry.add_recognizer(ip_recognizer)

# Add custom patterns for SSN or other identifiers if needed
ssn_pattern = r"\d{3}-\d{2}-\d{4}"
ssn_recognizer = PatternRecognizer(
    supported_entity="SSN",
    name="SSN Pattern Recognizer",
    patterns=[{"name": "SSN Pattern", "regex": ssn_pattern}]
)
#analyzer.registry.add_recognizer(ssn_recognizer)

recognizers = analyzer.registry.recognizers
print("Available Recognizers:")
for recognizer in recognizers:
    print(f"- {recognizer.name} ({recognizer.supported_entities})")



# Custom Recognizers for other PII entities (Example: PatternRecognizer)
# PII Detection Function
def detect_pii(text):
    # Detect PII
    results = analyzer.analyze(
        text=text,
        entities=pii_entities,
        language='en'
    )
    
    return results

# Optional: Anonymize PII
def anonymize_pii(text, results):
    anonymizer = AnonymizerEngine()
    
    anonymized_text = anonymizer.anonymize(
        text=text,
        analyzer_results=results
    )
    return anonymized_text.text

# Send to LLM
def send_to_llm(text):
    """ Sends sanitized text to LLM """
    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": text}
        ],
        max_tokens=500
    )
    
    return response.choices[0].message.content

# Main Pipeline
def main_pipeline(text):
    print("Analyzing for PII...")
    
    # Detect PII
    pii_results = detect_pii(text)
    
    if pii_results:
        print("PII Detected:")
        for res in pii_results:
            print(f"{res.entity_type}: {text[res.start:res.end]}")
        
        # Anonymize PII
        sanitized_text = anonymize_pii(text, pii_results)
        print("Sanitized Text:")
        print(sanitized_text)
        
        # Send only sanitized text to LLM
        llm_response = send_to_llm(sanitized_text)
    else:
        print("No PII Detected. Sending original text.")
        llm_response = send_to_llm(text)
    
    print("LLM Response:")
    print(llm_response)

# Example usage
input_text = "Hi, my name is John Anderson . You can reach me at abc@gmail.com. I am dignose with type 2 diabetic. Can you please suggest me some diet plan. My IP address is"

main_pipeline(input_text)