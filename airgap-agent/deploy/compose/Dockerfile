FROM python:3.11-slim
RUN useradd -m app
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir -e . && chown -R app /app
USER app
CMD ["python", "-c", "import airgap; print('airgap', airgap.__version__, 'ready')"]
