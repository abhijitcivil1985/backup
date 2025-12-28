

"""
This script demonstrates the detection, masking, and handling of Personally Identifiable Information (PII) 
from a given text using OpenAI's GPT-based models and LangChain.

Flow of the Code:
1. **Import Required Libraries**:
    - Imports necessary libraries such as `openai`, `re`, `json`, and LangChain components.

2. **Set OpenAI API Key**:
    - Configures the OpenAI API key for authentication.

3. **Define Input Text**:
    - Provides a sample text containing PII and healthcare-related information.

4. **Create a Prompt Template**:
    - Defines a LangChain `PromptTemplate` to instruct the model to identify PII in the text.
    - Specifies the types of PII to detect (e.g., email addresses, health insurance IDs, etc.).

5. **Initialize LangChain LLM**:
    - Creates a LangChain `LLMChain` object using the GPT-4 model and the defined prompt template.

6. **Run the PII Detection Chain**:
    - Sends the input text to the LLM chain to detect PII and receives the response.

7. **Parse the JSON Output**:
    - Attempts to parse the model's response into JSON format.
    - Handles errors if the response is not in valid JSON format.

8. **Define a Function to Mask PII**:
    - Implements a function `mask_pii` to replace detected PII values in the text with masked placeholders.

9. **Send Sanitized Text to LLM**:
    - Defines a function `send_to_llm` to send the sanitized (masked) text to the LLM for further processing.

10. **Mask the PII Data**:
    - Calls the `mask_pii` function to generate a masked version of the input text.

11. **Send Masked Text to LLM**:
    - Sends the masked text to the LLM using the `send_to_llm` function.

12. **Display Results**:
    - Prints the detected PII data in JSON format.
    - Displays the masked text.
    - Outputs the response from the LLM after processing the sanitized text.
"""
import openai

import re
import json
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

# Set your OpenAI API key
openai.api_key = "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"

# Sample text with PII
text = """
Hi, I am  John Anderson, and I’m seeking help with my Type 2 Diabetes. I was born on March 12,  and emailid is "abc@gmail.com", and my Health Insurance ID is HI123456789. I’m currently taking Metformin 500mg twice daily. My most recent blood sugar reading was 180 mg/dL yesterday. I was admitted to Central City Hospital on Feb 10, 2025, for a diabetic episode. My prescription number is RX987654321, and I have recent lab test results related to my condition. Can you help me manage my diabetes better?

"""

# PII detection prompt template
prompt_template = PromptTemplate(
    input_variables=["text"],
    template="""
Identify any Personally Identifiable Information (PII) in the given text.
Mark the type of PII detected (e.g.,   # Personal Identifiers
    "PHONE_NUMBER", "EMAIL_ADDRESS", "PERSON", "CREDIT_CARD", "LOCATION", "DATE_TIME",
    
    # Healthcare-related Identifiers (PHI)
    "Health Insurance ID", "Medical Record Number (MRN)", "Patient ID",
    "Prescription Numbers", "Lab Test Results", "Diagnosis Information", 
    "Treatment Information", "Physician Notes", "Biometric Data", "Genetic Information",
    "Hospital Admission Dates", "Discharge Dates",
    
    # System Identifiers
    "IP Address" etc) and extract the values.
Return the results in JSON format with 'Type' and 'Value' keys.

Text:
{text}
"""
)

# Create LangChain LLM with OpenAI model
llm = ChatOpenAI(model="gpt-4", temperature=0)
chain = LLMChain(llm=llm, prompt=prompt_template)

# Query the model
response = chain.run(text=text)

# Parse the JSON output
try:
    try:
        # Extract JSON part from the response
        json_start = response.find("{")
        json_end = response.rfind("}") + 1
        json_content = response[json_start:json_end]
        pii_data = json.loads(json_content)
    except json.JSONDecodeError as e:
        print(f"Failed to parse the PII detection results: {e}")
        exit()
except json.JSONDecodeError:
    print("Failed to parse the PII detection results.")
    exit()

# Function to mask PII
def mask_pii(text, pii_data):
    masked_text = text
    for pii in pii_data.get("PII", []):
        pii_value = pii["Value"]
        pii_type = pii["Type"]
        mask = f"<{pii_type}_MASKED>"
        masked_text = re.sub(re.escape(pii_value), mask, masked_text)
    return masked_text

# Send sanitized text to OpenAI GPT
def send_to_llm(text):
    """ Sends sanitized text to LLM """
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": text}
        ],
        max_tokens=500
    )
    
    return response.choices[0].message.content


# Mask the PII data
masked_text = mask_pii(text, pii_data)
llm_response = send_to_llm(masked_text)

# Display the results
print("\n🔍 PII Detection Results:")
print(json.dumps(pii_data, indent=4))

print("\n🔒 Masked Text:")
print(masked_text)

print("LLM Response:")
print(llm_response)

