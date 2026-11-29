from Database.CNS.db_config import DBLoader

class Treasure:
    def __init__(self):
        self.client = DBLoader.connect()
        self.db = self.client.get_database('ODS')
        self.collection = self.db.get_collection('OPENFIELD')

    def insert_data(self, data):
        if isinstance(data, list):
            return self.collection.insert_many(data)
        else:
            return self.collection.insert_one(data)

    def get_all_data(self):
        try:
            data = list(self.collection.find({}, {"_id": 0}))
            return data
        except Exception as e:
            print("DB ERROR:", e)
            return []


    def find_one(self):
        return self.collection.find_one()

    def find(self, query=None, projection=None):
        query = query or {}
        return self.collection.find(query, projection)