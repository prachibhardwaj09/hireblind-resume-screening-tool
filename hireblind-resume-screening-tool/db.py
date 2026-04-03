from pymongo import MongoClient

# Hardcoded MongoDB Atlas URI (for demo only)
uri = "mongodb+srv://mayankwhatsapp192004_db_user:mayankrathore@cluster0.parvdnw.mongodb.net/hireblind?retryWrites=true&w=majority"

client = MongoClient(uri)

db = client["hireblind"]

resumes_collection = db["resumes"]
logs_collection = db["logs"]