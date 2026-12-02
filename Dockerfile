# Use official lightweight Python runtime
FROM python:3.11-slim

# Set working directory inside container
WORKDIR /app

# Install dependencies first for layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project source code
COPY mock_data.py agent.py ./

# Run the agent when container starts (expects GOOGLE_API_KEY at runtime)
CMD ["python", "agent.py"]

# for amazon_bedrock
COPY mock_data.py agent.py agent_bedrock.py ./

# Run the AWS Bedrock production agent by default
CMD ["python", "agent_bedrock.py"]