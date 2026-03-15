import unittest
from data_model import DataModel

class TestMyDataModel(unittest.TestCase):
    def test_add_data(self):
        model = DataModel()
        data = {"temperature": 50, "humidity": 60, "pressure": 101}
        model.add_data(data)
        self.assertEqual(model.history["temperature"][-1], 50)
        self.assertEqual(model.history["humidity"][-1], 60)
        self.assertEqual(model.history["pressure"][-1], 101)

    def test_history_length(self):
        model = DataModel()
        for i in range(5):
            model.add_data({"temperature": i, "humidity": i, "pressure": i})
        history = model.get_history("temperature")
        self.assertEqual(len(history), 5)

if __name__ == '__main__':
    unittest.main()
