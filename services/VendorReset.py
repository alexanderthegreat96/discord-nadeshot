import requests
import json
from bs4 import BeautifulSoup
import re
from from_root import from_root


class VendorReset:
    def getUrls(self):
        try:
            data = requests.get(
                "https://rubenalamina.mx/the-division-weekly-vendor-reset/"
            )
            soup = BeautifulSoup(data.text, "html.parser")

            urls = []
            for link in soup.find_all("a"):
                print(link.get("href"))

        except Exception as e:
            print(
                "Unable to retrieve page contents from : https://rubenalamina.mx/the-division-weekly-vendor-reset/"
            )

    def getNamedGear(self):
        f = open(from_root("config/vendors.json"))
        data = json.load(f)
        return data["named"]

    def getBrands(self):
        f = open(from_root("config/vendors.json"))
        data = json.load(f)
        return data["brands"]

    def getQueryBrands(self):
        f = open(from_root("config/vendors.json"))
        data = json.load(f)
        return data["brand-keywords"]

    def keywords(self):
        keywords = self.getQueryBrands()

        data = []
        for key in keywords:
            data.append({"key": key, "value": keywords[key]})

        return data

    def remove_html_markup(self, s):
        tag = False
        quote = False
        out = ""

        for c in s:
            if c == "<" and not quote:
                tag = True
            elif c == ">" and not quote:
                tag = False
            elif (c == '"' or c == "'") and tag:
                quote = not quote
            elif not tag:
                out = out + c

        return out

    def parseVendorName(self, vendorName):
        return vendorName.replace(" ", "")

    def parseAttributes(self, attributes):
        attributes = attributes.replace("<br/>", ", ")
        return self.remove_html_markup(attributes)

    # def matchBrandOrItem(self,string, bigString):
    #     return regex.search('(?:'+string+'){e<=1}', bigString)

    def partial_search(self, text, pattern):
        # Escape special characters in the pattern
        escaped_pattern = re.escape(pattern)
        # Create a regular expression pattern for partial matching
        partial_pattern = f".*{escaped_pattern}.*"
        # Search for the pattern in the text
        matches = re.findall(partial_pattern, text, re.IGNORECASE)
        if matches:
            return True
        else:
            return False

    def matchBrandOrItem(self, fullTitle, keyword):
        if re.search(fullTitle, keyword):
            return True
        else:
            return False

    def gear(self):
        url = "https://rubenalamina.mx/division/gear.json"
        data = dict()
        try:
            query = requests.get(url)

            if query.status_code == 200:
                jsonData = json.loads(json.dumps(query.json()))

                data["WhiteHouse"] = []
                data["Countdown"] = []
                data["TheTheater"] = []
                data["TheCampus"] = []
                data["Haven"] = []
                data["Clan"] = []
                data["Benitez"] = []
                data["DZWest"] = []
                data["DZEast"] = []
                data["DZSouth"] = []
                data["Cassie"] = []
                data["Castle"] = []

                for item in jsonData:
                    itemData = {
                        "name": item["name"],
                        "brand": item["brand"],
                        "slot": item["slot"],
                        "armor": item["armor"],
                        "core": self.parseAttributes(item["core"]),
                        "attributes": self.parseAttributes(item["attributes"]),
                        "talents": self.parseAttributes(item["talents"]),
                    }

                    if self.parseVendorName(item["vendor"]) in data:
                        data[self.parseVendorName(item["vendor"])].append(itemData)
            else:
                data["error"] = "Unable to access resource on rubenalamina.mx"
        except Exception as e:
            data = data
        return data

    def weapons(self):
        url = "https://rubenalamina.mx/division/weapons.json"
        data = dict()
        try:
            query = requests.get(url)
            if query.status_code == 200:
                jsonData = json.loads(json.dumps(query.json()))

                data["WhiteHouse"] = []
                data["Countdown"] = []
                data["TheTheater"] = []
                data["TheCampus"] = []
                data["Haven"] = []
                data["Clan"] = []
                data["Benitez"] = []
                data["DZWest"] = []
                data["DZEast"] = []
                data["DZSouth"] = []
                data["Cassie"] = []
                data["Castle"] = []

                for item in jsonData:
                    itemData = {
                        "name": item["name"],
                        "dmg": item["dmg"],
                        "rpm": item["rpm"],
                        "talent": item["talent"],
                        "attributes": self.parseAttributes(item["attribute1"])
                        + ","
                        + self.parseAttributes(item["attribute2"])
                        + ","
                        + self.parseAttributes(item["attribute3"]),
                    }

                    if self.parseVendorName(item["vendor"]) in data:
                        data[self.parseVendorName(item["vendor"])].append(itemData)

            else:
                data["error"] = "Unable to access resource on rubenalamina.mx"
        except Exception as e:
            data = data
        return data

    def mods(self):
        url = "https://rubenalamina.mx/division/mods.json"
        data = dict()
        try:
            query = requests.get(url)
            if query.status_code == 200:
                jsonData = json.loads(json.dumps(query.json()))

                data["WhiteHouse"] = []
                data["Countdown"] = []
                data["TheTheater"] = []
                data["TheCampus"] = []
                data["Haven"] = []
                data["Clan"] = []
                data["Benitez"] = []
                data["DZWest"] = []
                data["DZEast"] = []
                data["DZSouth"] = []
                data["Cassie"] = []
                data["Castle"] = []

                for item in jsonData:
                    itemData = {
                        "name": item["name"],
                        "attributes": self.parseAttributes(item["attributes"]),
                    }

                    if self.parseVendorName(item["vendor"]) in data:
                        data[self.parseVendorName(item["vendor"])].append(itemData)

            else:
                data["error"] = "Unable to access resource on rubenalamina.mx"
        except Exception as e:
            data = data

        return data

    def gearText(self):
        url = "https://rubenalamina.mx/division/gear.json"
        data = dict()
        try:
            query = requests.get(url)
            if query.status_code == 200:
                jsonData = json.loads(json.dumps(query.json()))

                data["WhiteHouse"] = []
                data["Countdown"] = []
                data["TheTheater"] = []
                data["TheCampus"] = []
                data["Haven"] = []
                data["Clan"] = []
                data["Benitez"] = []
                data["DZWest"] = []
                data["DZEast"] = []
                data["DZSouth"] = []
                data["Cassie"] = []
                data["Castle"] = []

                importantGear = self.getNamedGear()
                importantBrand = self.getBrands()

                for item in jsonData:
                    itemData = "```"

                    if item["name"].replace(" ", "") in importantGear:
                        itemData += ""
                        itemData += "Name: " + item["name"] + " [*]\n"
                    else:
                        itemData += "Name: " + item["name"] + "\n"

                    if item["brand"].replace(" ", "") in importantBrand:
                        itemData += "Brand: " + item["brand"] + " [*]\n"
                    else:
                        itemData += "Brand: " + item["brand"] + "\n"

                    itemData += "Type: " + item["slot"] + "\n"
                    itemData += "Armor: " + item["armor"] + "\n"
                    itemData += "Core: " + self.parseAttributes(item["core"]) + "\n"
                    itemData += (
                        "Attributes: " + self.parseAttributes(item["attributes"]) + "\n"
                    )
                    if self.parseAttributes(item["talents"]) != "-":
                        itemData += (
                            "Talents: " + self.parseAttributes(item["talents"]) + "\n"
                        )
                    itemData += "``` \n"

                    if self.parseVendorName(item["vendor"]) in data:
                        data[self.parseVendorName(item["vendor"])].append(itemData)
            else:
                data["error"] = "Unable to access resource on rubenalamina.mx"
        except Exception as e:
            data = data

        return data

    def weaponsText(self):
        url = "https://rubenalamina.mx/division/weapons.json"
        data = dict()
        try:
            query = requests.get(url)
            if query.status_code == 200:
                jsonData = json.loads(json.dumps(query.json()))

                data["WhiteHouse"] = []
                data["Countdown"] = []
                data["TheTheater"] = []
                data["TheCampus"] = []
                data["Haven"] = []
                data["Clan"] = []
                data["Benitez"] = []
                data["DZWest"] = []
                data["DZEast"] = []
                data["DZSouth"] = []
                data["Cassie"] = []
                data["Castle"] = []

                importantGear = self.getNamedGear()

                for item in jsonData:
                    itemData = "```"
                    if item["name"].replace(" ", "") in importantGear:
                        itemData += "Name: " + item["name"] + " [*]\n"
                    else:
                        itemData += "Name: " + item["name"] + "\n"
                    itemData += "Damage: " + item["dmg"] + "\n"
                    itemData += "RPM: " + str(item["rpm"]) + "\n"
                    itemData += (
                        "Attributes: "
                        + self.parseAttributes(item["attribute1"])
                        + ","
                        + self.parseAttributes(item["attribute2"])
                        + ","
                        + self.parseAttributes(item["attribute3"])
                        + "\n"
                    )
                    itemData += "``` \n"

                    if self.parseVendorName(item["vendor"]) in data:
                        data[self.parseVendorName(item["vendor"])].append(itemData)
            else:
                data["error"] = "Unable to access resource on rubenalamina.mx"
        except Exception as e:
            data = data
        return data

    def modsText(self):
        url = "https://rubenalamina.mx/division/mods.json"
        data = dict()
        try:
            query = requests.get(url)
            if query.status_code == 200:
                jsonData = json.loads(json.dumps(query.json()))
                data["WhiteHouse"] = []
                data["Countdown"] = []
                data["TheTheater"] = []
                data["TheCampus"] = []
                data["Haven"] = []
                data["Clan"] = []
                data["Benitez"] = []
                data["DZWest"] = []
                data["DZEast"] = []
                data["DZSouth"] = []
                data["Cassie"] = []
                data["Castle"] = []

                for item in jsonData:
                    itemData = "```"
                    itemData += "Name: " + item["name"] + "\n"
                    itemData += (
                        "Attributes: " + self.parseAttributes(item["attributes"]) + "\n"
                    )
                    itemData += "``` \n"

                    if self.parseVendorName(item["vendor"]) in data:
                        data[self.parseVendorName(item["vendor"])].append(itemData)
            else:
                data["error"] = "Unable to access resource on rubenalamina.mx"
        except Exception as e:
            data = data
        return data

    def scoutVendors(self):
        importantGear = self.getNamedGear()
        importantBrand = self.getBrands()

        gear = self.gear()
        weapons = self.weapons()

        data = dict()

        data["must-buy-gear"] = []
        data["must-buy-brands"] = []

        if "error" not in gear:
            for key in gear:
                if key:
                    for item in gear[key]:
                        itemData = {
                            "foundAt": key,
                            "name": item["name"],
                            "brand": item["brand"],
                            "slot": item["slot"],
                            "armor": item["armor"],
                            "core": self.parseAttributes(item["core"]),
                            "attributes": self.parseAttributes(item["attributes"]),
                            "talents": self.parseAttributes(item["talents"]),
                        }

                        for impItem in importantGear:
                            if self.matchBrandOrItem(item["name"], impItem):
                                data["must-buy-gear"].append(itemData)

                        for impItem in importantGear:
                            if self.matchBrandOrItem(item["brand"], impItem):
                                data["must-buy-brands"].append(itemData)

        if "error" not in weapons:
            for key in weapons:
                if key:
                    for item in weapons[key]:
                        itemData = {
                            "foundAt": key,
                            "name": item["name"],
                            "dmg": item["dmg"],
                            "rpm": item["rpm"],
                            "talent": item["talent"],
                            "attributes": item["attributes"],
                        }

                        if item["name"].replace(" ", "") in importantGear:
                            data["must-buy-gear"].append(itemData)

        return data

    def scoutVendorsText(self):
        importantGear = self.getNamedGear()
        importantBrand = self.getBrands()

        gear = self.gear()
        weapons = self.weapons()

        data = dict()

        data["must-buy-gear"] = []
        data["must-buy-brands"] = []
        data["must-buy-weapons"] = []

        if "error" not in gear:
            for key in gear:
                if key:
                    for item in gear[key]:
                        itemData = "```"
                        itemData += "Found at: " + key + "\n"
                        itemData += "Name: " + item["name"] + "\n"
                        itemData += "Brand: " + item["brand"] + "\n"
                        itemData += "Type: " + item["slot"] + "\n"
                        itemData += "Armor: " + item["armor"] + "\n"
                        itemData += "Core: " + self.parseAttributes(item["core"]) + "\n"
                        itemData += (
                            "Attributes: "
                            + self.parseAttributes(item["attributes"])
                            + "\n"
                        )
                        if self.parseAttributes(item["talents"]) != "-":
                            itemData += (
                                "Talents: "
                                + self.parseAttributes(item["talents"])
                                + "\n"
                            )
                        itemData += "``` \n"

                        for impItem in importantGear:
                            if self.matchBrandOrItem(item["name"], impItem):
                                data["must-buy-gear"].append(itemData)

                        for impItemBrand in importantBrand:
                            if self.matchBrandOrItem(item["brand"], impItemBrand):
                                data["must-buy-brands"].append(itemData)

        if "error" not in weapons:
            for key in weapons:
                if key:
                    for item in weapons[key]:
                        itemData = "```"
                        itemData += "Found at: " + key + "\n"
                        itemData += "Name: " + item["name"] + "\n"
                        itemData += "Damage: " + item["dmg"] + "\n"
                        itemData += "RPM: " + str(item["rpm"]) + "\n"
                        itemData += "Attributes: " + item["attributes"] + "  \n"
                        itemData += "``` \n"

                        for impItem in importantGear:
                            if self.matchBrandOrItem(item["name"], impItem):
                                data["must-buy-weapons"].append(itemData)

        return data

    def scoutBrand(self, brand=""):
        data = dict()
        if brand:
            brands = self.getQueryBrands()
            if brand in brands:
                query = brands[brand]
                gear = self.gear()

                data["found-gear"] = []
                data["brand"] = query

                if "error" not in gear:
                    for key in gear:
                        if key:
                            for item in gear[key]:
                                itemData = {
                                    "foundAt": key,
                                    "name": item["name"],
                                    "brand": item["brand"],
                                    "slot": item["slot"],
                                    "armor": item["armor"],
                                    "core": self.parseAttributes(item["core"]),
                                    "attributes": self.parseAttributes(
                                        item["attributes"]
                                    ),
                                    "talents": self.parseAttributes(item["talents"]),
                                }

                                if self.matchBrandOrItem(item["brand"], query):
                                    data["found-gear"].append(itemData)

        return data

    def scoutBrandText(self, brand=""):
        data = dict()
        if brand:
            brands = self.getQueryBrands()
            if brand in brands:
                query = brands[brand]
                gear = self.gear()

                data["found-gear"] = []
                data["brand"] = query

                if "error" not in gear:
                    for key in gear:
                        if key:
                            for item in gear[key]:
                                itemData = "```"
                                itemData += "Found at: " + key + "\n"
                                itemData += "Name: " + item["name"] + "\n"
                                itemData += "Brand: " + item["brand"] + "\n"
                                itemData += "Type: " + item["slot"] + "\n"
                                itemData += "Armor: " + item["armor"] + "\n"
                                itemData += (
                                    "Core: " + self.parseAttributes(item["core"]) + "\n"
                                )
                                itemData += (
                                    "Attributes: "
                                    + self.parseAttributes(item["attributes"])
                                    + "\n"
                                )
                                if self.parseAttributes(item["talents"]) != "-":
                                    itemData += (
                                        "Talents: "
                                        + self.parseAttributes(item["talents"])
                                        + "\n"
                                    )
                                itemData += "``` \n"

                                if self.matchBrandOrItem(item["brand"], query):
                                    data["found-gear"].append(itemData)
        return data

    def searchGear(self, name=None, brand=None, category=None, talent=None):
        gear = self.gear()

        data = {"found-gear": [], "category": {}}

        data["category"]["chest"] = []
        data["category"]["backpack"] = []
        data["category"]["kneepads"] = []
        data["category"]["gloves"] = []
        data["category"]["holster"] = []
        data["category"]["mask"] = []

        if "error" not in gear:
            for key in gear:
                if key:
                    for item in gear[key]:
                        itemData = {
                            "foundAt": key,
                            "name": item["name"],
                            "brand": item["brand"],
                            "slot": item["slot"],
                            "armor": item["armor"],
                            "core": self.parseAttributes(item["core"]),
                            "attributes": self.parseAttributes(item["attributes"]),
                            "talents": self.parseAttributes(item["talents"]),
                        }

                        if name:
                            if self.partial_search(item["name"].lower(), name.lower()):
                                data["found-gear"].append(itemData)

                        if brand:
                            if self.partial_search(
                                item["brand"].lower(), brand.lower()
                            ):
                                data["found-gear"].append(itemData)

                        if talent:
                            if self.partial_search(
                                item["talents"].lower(), talent.lower()
                            ):
                                data["found-gear"].append(itemData)

                        if category:
                            if item["slot"].lower() == category.lower():
                                data["category"][category].append(itemData)

        return data

    def searchWeapon(self, name=None, talent=None):
        weapons = self.weapons()

        data = {"found-weapons": []}

        if "error" not in weapons:
            for key in weapons:
                if key:
                    for item in weapons[key]:
                        itemData = {
                            "foundAt": key,
                            "name": item["name"],
                            "dmg": item["dmg"],
                            "rpm": item["rpm"],
                            "talent": item["talent"],
                            "attributes": item["attributes"],
                        }

                        if name:
                            if self.partial_search(item["name"].lower(), name.lower()):
                                data["found-weapons"].append(itemData)

                        if talent:
                            if self.partial_search(
                                item["talent"].lower(), talent.lower()
                            ):
                                data["found-weapons"].append(itemData)

        return data

    def searchGearText(self, name=None, brand=None, category=None, talent=None):
        gear = self.gear()
        weapons = self.weapons()

        data = {"found-gear": [], "found-weapons": [], "category": {}}

        data["category"]["chest"] = []
        data["category"]["backpack"] = []
        data["category"]["kneepads"] = []
        data["category"]["gloves"] = []
        data["category"]["holster"] = []
        data["category"]["mask"] = []

        if "error" not in gear:
            for key in gear:
                if key:
                    for item in gear[key]:
                        itemData = "```"
                        itemData += "Found at: " + key + "\n"
                        itemData += "Name: " + item["name"] + "\n"
                        itemData += "Brand: " + item["brand"] + "\n"
                        itemData += "Type: " + item["slot"] + "\n"
                        itemData += "Armor: " + item["armor"] + "\n"
                        itemData += "Core: " + self.parseAttributes(item["core"]) + "\n"
                        itemData += (
                            "Attributes: "
                            + self.parseAttributes(item["attributes"])
                            + "\n"
                        )
                        if self.parseAttributes(item["talents"]) != "-":
                            itemData += (
                                "Talents: "
                                + self.parseAttributes(item["talents"])
                                + "\n"
                            )
                        itemData += "``` \n"

                        if name:
                            if self.partial_search(item["name"].lower(), name.lower()):
                                data["found-gear"].append(itemData)

                        if brand:
                            if self.partial_search(
                                item["brand"].lower(), brand.lower()
                            ):
                                data["found-gear"].append(itemData)

                        if talent:
                            if self.partial_search(
                                item["talents"].lower(), talent.lower()
                            ):
                                data["found-gear"].append(itemData)

                        if category:
                            if item["slot"].lower() == category.lower():
                                data["category"][category].append(itemData)
        if "error" not in weapons:
            for key in weapons:
                if key:
                    for item in weapons[key]:
                        itemData = "```"
                        itemData += "Found at: " + key + "\n"
                        itemData += "Name: " + item["name"] + "\n"
                        itemData += "Damage: " + item["dmg"] + "\n"
                        itemData += "RPM: " + str(item["rpm"]) + "\n"
                        itemData += "Attributes: " + item["attributes"] + "  \n"
                        itemData += "Talent: " + item["talent"] + "  \n"
                        itemData += "``` \n"

                        if name:
                            if self.partial_search(item["name"].lower(), name.lower()):
                                data["found-weapons"].append(itemData)

                        if talent:
                            if self.partial_search(
                                item["talent"].lower(), talent.lower()
                            ):
                                data["found-weapons"].append(itemData)

        return data

    def searchWeaponText(self, name=None, talent=None):
        weapons = self.weapons()
        data = {"found-weapons": []}

        if "error" not in weapons:
            for key in weapons:
                if key:
                    for item in weapons[key]:
                        itemData = "```"
                        itemData += "Found at: " + key + "\n"
                        itemData += "Name: " + item["name"] + "\n"
                        itemData += "Damage: " + item["dmg"] + "\n"
                        itemData += "RPM: " + str(item["rpm"]) + "\n"
                        itemData += "Attributes: " + item["attributes"] + "  \n"
                        itemData += "Talent: " + item["talent"] + "  \n"
                        itemData += "``` \n"

                        if name:
                            if self.partial_search(item["name"].lower(), name.lower()):
                                data["found-weapons"].append(itemData)

                        if talent:
                            if self.partial_search(
                                item["talent"].lower(), talent.lower()
                            ):
                                data["found-weapons"].append(itemData)

        return data

    def searchMod(self, name=None):
        mods = self.mods()

        data = {"found-mods": []}
        if "error" not in mods:
            for key in mods:
                if key:
                    for item in mods[key]:
                        itemData = {
                            "foundAt": key,
                            "name": item["name"],
                            "attributes": self.parseAttributes(item["attributes"]),
                        }

                        if name:
                            if self.partial_search(
                                item["attributes"].lower(), name.lower()
                            ):
                                data["found-mods"].append(itemData)

        return data

    def searchModText(self, name=None):
        mods = self.mods()

        data = {"found-mods": []}
        if "error" not in mods:
            for key in mods:
                if key:
                    for item in mods[key]:
                        itemData = "```"
                        itemData += "Found at: " + key + "\n"
                        itemData += "Name: " + item["name"] + "\n"
                        itemData += "Attributes: " + item["attributes"] + "\n"
                        itemData += "```\n"

                        if name:
                            if self.partial_search(
                                item["attributes"].lower(), name.lower()
                            ):
                                data["found-mods"].append(itemData)

        return data
