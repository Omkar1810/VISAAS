from google import genai

client = genai.Client(api_key="AIzaSyCSuTPOjHkmHhUUSgNg6FOOVYSGJORjdgk")

for model in client.models.list():
    print(model.name)
