
"""
Flow of the Code:

1. **Import Required Libraries**:
    - Import necessary modules for PII detection, anonymization, and interaction with OpenAI GPT.

2. **Set Up OpenAI API Key**:
    - Define and set the OpenAI API key for GPT interaction.

3. **Define PII Entities**:
    - List all the PII entities, including healthcare-related identifiers.

4. **Initialize Analyzer Engine**:
    - Create an instance of `AnalyzerEngine` for PII detection.

5. **Add Predefined Recognizers**:
    - Add predefined recognizers for email, phone, IP address, and other common PII.

6. **Add Custom Recognizers**:
    - Define regex patterns for healthcare-related PII (e.g., Health Insurance ID, MRN, Prescription Numbers).
    - Create custom recognizers using `PatternRecognizer` and register them with the analyzer.

7. **Define PII Detection Function**:
    - Implement `detect_pii` to analyze text and detect PII entities.

8. **Define PII Anonymization Function**:
    - Implement `anonymize_pii` to anonymize detected PII in the text.

9. **Define Function to Send Text to OpenAI GPT**:
    - Implement `send_to_llm` to send sanitized text to GPT and retrieve the response.

10. **Main Pipeline Function**:
     - Implement `main_pipeline` to:
        - Detect PII in the input text.
        - Anonymize detected PII.
        - Send sanitized text to GPT.
        - Print the results at each step.

11. **Example Input Text**:
     - Provide a sample input text containing PII and healthcare-related information.

12. **Execute the Pipeline**:
     - Call `main_pipeline` with the example input text to demonstrate the workflow.
"""
from presidio_analyzer import AnalyzerEngine, PatternRecognizer,Pattern
from presidio_analyzer.predefined_recognizers import (
    EmailRecognizer,
    PhoneRecognizer,
    SpacyRecognizer,
    IpRecognizer
)
from presidio_anonymizer import AnonymizerEngine
import openai
import re

# OpenAI API Key (replace with your key)
OPENAI_API_KEY = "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"
openai.api_key = OPENAI_API_KEY

# Define healthcare-related PII entities
pii_entities = [
    # Personal Identifiers
    "PHONE_NUMBER", "EMAIL_ADDRESS", "PERSON", "CREDIT_CARD", "LOCATION", "DATE_TIME",
    
    # Healthcare-related Identifiers (PHI)
    "Health Insurance ID", "Medical Record Number (MRN)", "Patient ID",
    "Prescription Numbers", "Lab Test Results", "Diagnosis Information", 
    "Treatment Information", "Physician Notes", "Biometric Data", "Genetic Information",
    "Hospital Admission Dates", "Discharge Dates",
    
    # System Identifiers
    "IP Address"
]

# Initialize the analyzer engine
analyzer = AnalyzerEngine()

# Add predefined recognizers
email_recognizer = EmailRecognizer()
phone_recognizer = PhoneRecognizer()
ip_recognizer = IpRecognizer()
spacy_recognizer = SpacyRecognizer()

# Add predefined recognizers to the analyzer
analyzer.registry.add_recognizer(email_recognizer)
analyzer.registry.add_recognizer(phone_recognizer)
analyzer.registry.add_recognizer(ip_recognizer)
analyzer.registry.add_recognizer(spacy_recognizer)

# Add custom pattern recognizers for healthcare-related PII
# Regex patterns for Healthcare-related entities
health_insurance_pattern = r"\b[Hh][Ii]\d{9}\b"  # Example for Health Insurance ID like 'HI123456789'
mrn_pattern = r"\bMRN-\d{6}\b"  # Example: MRN-123456
prescription_pattern = r"\bRX\d{9}\b"  # Example: RX123456789

# Custom recognizers for Health Insurance ID, MRN, and Prescription Number
health_insurance_recognizer = PatternRecognizer(
    supported_entity="Health Insurance ID",
    name="Health Insurance ID Recognizer",
    patterns=[Pattern(name="Health Insurance Pattern", regex=health_insurance_pattern, score=0.85)]
)

mrn_recognizer = PatternRecognizer(
    supported_entity="Medical Record Number (MRN)",
    name="MRN Recognizer",
    patterns=[Pattern(name="MRN Pattern", regex=mrn_pattern, score=0.85)]
)

prescription_recognizer = PatternRecognizer(
    supported_entity="Prescription Numbers",
    name="Prescription Recognizer",
    patterns=[Pattern(name="Prescription Pattern", regex=prescription_pattern,score=0.85)]
)
#
# Register custom recognizers
analyzer.registry.add_recognizer(health_insurance_recognizer)
analyzer.registry.add_recognizer(mrn_recognizer)
analyzer.registry.add_recognizer(prescription_recognizer)

# PII Detection Function
def detect_pii(text):
    results = analyzer.analyze(
        text=text,
        entities=pii_entities,
        language='en'
    )
    return results

# Anonymize PII
def anonymize_pii(text, results):
    anonymizer = AnonymizerEngine()
    anonymized_text = anonymizer.anonymize(
        text=text,
        analyzer_results=results
    )
    return anonymized_text.text

# Send sanitized text to OpenAI GPT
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




# Main Pipeline Function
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
        
        # Send sanitized text to LLM
        llm_response = send_to_llm(sanitized_text)
    else:
        print("No PII Detected. Sending original text.")
        llm_response = send_to_llm(text)
    
    print("LLM Response:")
    print(llm_response)

# Example input text (healthcare context)
input_text = """
Hi, I am  Abhijit Dutta, and I’m seeking help with my Type 2 Diabetes. I was born on 1985 December and emailid is "abc@gmail.com", and my Health Insurance ID is HI123456789. I’m currently taking Metformin 500mg twice daily. My most recent blood sugar reading was 180 mg/dL yesterday. I consumed sweet dessert during my last meal and not feeling well . Can you help me manage my current blood sugar spikes?
"""

# Execute the pipeline
main_pipeline(input_text)
