import re


class FormatNumber:
    def __init__(self):
        pass

    def is_number(self, s):
        if not isinstance(s, int):
            s = re.sub(r"[^0-9]", "", s)

        returns = {}

        try:
            float(s)  # for int, long and float
            returns["type"] = "float"
        except ValueError:
            try:
                complex(s)  # for complex
                returns["type"] = "complex"
            except ValueError:
                returns["error"] = "not_a_number"

        return returns

    def convertToNumber(self, number):
        if number is None:
            return None

        if not isinstance(number, int):
            number = re.sub(r"[^0-9]", "", number)

        if "error" not in self.is_number(number):
            if self.is_number(number)["type"] == "float":
                return float(number)
            elif self.is_number(number)["type"] == "complex":
                return complex(number)
            else:
                return "0"
        else:
            return None

    def format(self, number):
        number = self.convertToNumber(number)

        if number is None:
            return "0.00"

        string = "%d" % number
        generator = reversed(
            [
                value + ","
                if (index != 0 and value != "-" and index % 3 == 0)
                else value
                for index, value in enumerate(reversed(string))
            ]
        )
        return "".join(generator)
