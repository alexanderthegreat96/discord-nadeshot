import random


class Kill:
    def __init__(self, who: str = "mike") -> None:
        self.__who = who.capitalize() if who else None
        self.__find_types = [
            "Target Acquisition Commencing: Initiating target acquisition procedures...",
            "Scanning for Adversarial Presence: Conducting scans for adversarial presence; stand by...",
            "Surveillance Protocol Activated: Activating surveillance protocol to identify potential targets...",
            "Seeking Hostile Signatures: Scouring the area for hostile signatures; maintaining vigilance...",
            "Initiating Reconnaissance Sweep: Commencing reconnaissance sweep for target identification...",
            "Electronic Target Profiling: Engaging electronic target profiling for precision identification...",
            "Sensor Sweep for Threat Assessment: Executing sensor sweep for comprehensive threat assessment...",
            "Tracking Potential Targets: Initiating tracking procedures for potential targets in the vicinity...",
            "Target Search and Verify: Conducting target search and verification; exercise caution...",
            "Optical Target Identification: Employing optical sensors for precise target identification...",
        ]
        self.__seek_types = [
            "Booting up Hound Protocols...",
            "Initializing target lock; engaging ...",
            "Commencing boot sequence for precision strike on designated coordinates...",
            "Activating hostile acquisition protocol for imminent engagement...",
            "Initiating covert infiltration for target reconnaissance...",
            "Executing boot procedure for strategic targeting on high-priority objectives...",
            "Booting up rapid threat response for immediate neutralization...",
            "Initiating tactical homing sequence for precision tracking...",
            "Executing boot protocol for priority asset elimination operation...",
            "Booting up stealthy pursuit protocol for silent target approach...",
        ]

        self.__ammo_types = [
            "Quantum Piercer Rounds",
            "Neutronium Shredder Shells",
            "Photon Blaster Cartridges",
            "Plasma Surge Projectiles",
            "Hyperion Disruptor Bullets",
            "Dark Matter Annihilator Rounds",
            "Chrono-Grenade Ammo",
            "Nanite Swarm Pellets",
            "Sonic Resonance Bullets",
            "Biohazard Infusion Capsules",
            "Electrostatic Pulse Casings",
            "Vortex Impactor Cartridges",
            "Solar Flare Burst Rounds",
            "Venomous Serpent Slugs",
            "Magnetic Storm Pellets",
            "Gravity Well Warheads",
            "Aetheric Surge Shells",
            "Cryo-Cluster Munitions",
            "Rift-Tearer Projectiles",
            "Arcane Rune Shotshells",
            "Mercury-Infused Hollow Point Ammo",
        ]

        self.__greet_messages = [
            "Well Executed, Commander!",
            "Outstanding Decision, Captain!",
            "Impressive Strategy, General!",
            "Bravo Zulu, Sergeant!",
            "Exemplary Leadership, Major!",
            "Top-Notch Performance, Lieutenant!",
            "Job Well Done, Private!",
            "Great Tactical Insight, Colonel!",
            "Exceptional Mission Success, Admiral!",
            "A Salute to Your Excellence, Ensign!",
            "Solid Execution, Gunnery Sergeant!",
            "Kudos on a Flawless Operation, Commander!",
            "Superb Initiative, Lieutenant Colonel!",
            "Hats Off to Your Skill, Warrant Officer!",
            "A Stellar Display of Competence, Brigadier General!",
            "First-Class Decision-Making, Chief Warrant Officer!",
            "Fantastic Leadership, Captain!",
            "Thoroughly Impressed, Major General!",
            "Well Deserved, Master Sergeant!",
            "Great Choice, Sir!",
        ]

        self.__military_apologies = [
            "My Apologies, Commander.",
            "Regretfully, Colonel.",
            "I Extend My Apologies, Major.",
            "Apologies for the Oversight, Captain.",
            "Acknowledging the Error, General.",
            "I Humbly Apologize, Lieutenant Colonel.",
            "My Sincere Apologies, Private.",
            "Accept My Regrets, Admiral.",
            "Apologies for any Disruption, Ensign.",
            "I Apologize for the Confusion, Warrant Officer.",
            "Regrettable Mistake, Gunnery Sergeant.",
            "My Apologies for the Inconvenience, Chief Warrant Officer.",
            "I Offer My Sincere Regrets, Brigadier General.",
            "Apologies for the Oversight, Chief.",
            "I Take Responsibility and Apologize, Lieutenant.",
            "I Extend My Apologies and Respect, Sergeant Major.",
            "Apologies for any Inconvenience Caused, Commander.",
            "My Sincere Regrets, Master Sergeant.",
            "I Apologize for the Miscommunication, Lieutenant General.",
            "I Am Truly Sorry, Admiral.",
        ]

        self.__has_scaped = random.choice([True, False])

    def target(self):
        return self.__who + ", targeted, please wait..."

    def find(self):
        return random.choice(self.__find_types)

    def seek(self):
        return random.choice(self.__seek_types)

    def lock(self):
        return "Locking on target..."

    def fire(self):
        return "Firing: " + random.choice(self.__ammo_types)

    def eliminate(self):
        if not self.__has_scaped:
            offensive_terms: list = [
                # Racial slurs
                "niggers",
                "niggas",
                "niggaz",
                "coons",
                "spics",
                "spigs",
                "beaners",
                "darkies",
                "chinks",
                "gooks",
                "kikes",
                "ragheads",
                "towelheads",
                "wetbacks",
                "redskins",
                "halfbreed",
                "whitey",
                "cracker",
                "porchmonkey",
                # Religious slurs
                "jews",
                "muslims",
                "islamists",
                "terrorists",
                "hijabis",
                "infidels",
                "kafir",
                "muzzies",
                "papists",
                # LGBTQ+ slurs
                "fags",
                "faggots",
                "dykes",
                "trannies",
                "shemales",
                "he-shes",
                "queers",
                "homos",
                "gays",
                "lesbians",
                "gayz",
                "trans",
                "fag",
                "dyke",
                "sissies",
                "poofs",
                "twinks",
                "butches",
                # Gender-based slurs
                "bitches",
                "sluts",
                "whores",
                "hoes",
                "thots",
                "cunts",
                "pussies",
                "whore",
                "slag",
                "skank",
                # Disability slurs
                "retards",
                "cripples",
                "spastics",
                "midgets",
                "dumbs",
                "mongs",
                "monkeys",
                # Other offensive terms
                "nuggets",
                "hoppers",
                "bastards",
                "freaks",
                "aliens",
                "illegals",
                "pedos",
                "pervs",
                "incels",
                # Add more as needed, but always prioritize inclusivity and respect
            ]
            if self.__who.lower() not in offensive_terms:
                return "Target: " + self.__who + ", terminated!"

            else:
                return (
                    str(random.randint(10, 10000)) + " " + self.__who + ", terminated !"
                )

        return "Target: " + self.__who + ", managed to escape, try again..."

    def congratulate(self):
        if not self.__has_scaped:
            return random.choice(self.__greet_messages)
        return random.choice(self.__military_apologies)
