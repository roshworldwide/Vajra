"""Design briefs 5 to 8: storage that dwarfs the load, doors that must open offline, fan-out, and local time."""


def c(text, right, why):
    return {"text": text, "right": right, "why": why}


briefs = [
    {
        "id": "brief-photo-backup",
        "title": "A safe place for family photos",
        "brief": """
        An association offers its 5,000 members a backup for photos. A member takes 12 photos a day on average, 3 million bytes each. On Sunday evenings ten times as many arrive as usual. Photos are kept until the member deletes them. Plan for the first year.

        Members expect one thing above all: a photo that the app calls “safe” still exists in ten years.
        """,
        "people": 5000, "per_day": 12, "peak": 10, "bytes": 3000000, "days": 365,
        "ask": [
            "How many copies does “safe” mean, and in how many buildings?",
            "How long after deleting must a photo be gone from every copy?",
            "Who pays when a member stores 200 GB of video?",
            "What happens to the photos when somebody leaves the association or dies?",
            "Must the association be unable to look at the photos?",
        ],
        "simplest": """
        The load is small: 0.7 photos a second, about 7 on Sunday evening. The amount is large: 65.7 TB after a year for a single copy, and twice that for two. So this is a storage problem with a small program next to it.

        Rent storage for large files instead of running disks. One database table lists the photos: member, number, size, checksum, time, state. The app sends the photo, the program stores it, reads the checksum back, waits for the second copy, and only then sets the state to “safe”. The app shows this state and nothing more optimistic.

        At the peak about 167 megabits a second arrive. That is the number to compare with the internet connection.

        Money decides the design. Ask for the price of 1 TB for a month, multiply by 131, and show the association the first and the third year before you write any code.
        """,
        "twist": """
        To save money, somebody adds a clever step. If two photos have the same checksum, only one file is stored, and both members point to it. In families this saves a fifth of the space.

        In June a grandfather tidies up and deletes 300 photos. In July his daughter opens her album, and 300 photos are missing.
        """,
        "broke": [
            c("Each file belongs to exactly one member", True, "Deleting a photo used to mean deleting its file. Now a file may only go when nobody points to it any more."),
            c("The two copies are in different buildings", False, "Both copies were deleted correctly, in both buildings. Backups do not protect against an order that the system follows faithfully."),
            c("Deleting takes effect at once and for good", True, "It was harmless while only the owner could lose something. A waiting time of 30 days would have saved the album, whatever the cause."),
            c("The checksum tells different photos apart", False, "The 300 files really were the same photos. The comparison was right, and the rule for deleting was wrong."),
        ],
        "review": [
            "At which step exactly may the app say “safe”?",
            "Has somebody tried to get 1,000 photos back, or only to store them?",
            "How do you notice a file that became damaged on the disk?",
            "How do you meet the promise to delete, when copies and shared files exist?",
            "What does the third year cost, when the photos of the first two are still there?",
        ],
    },
    {
        "id": "brief-door-access",
        "title": "Doors that know who may enter",
        "brief": """
        A shared workshop has 300 members, 14 doors and machines that can hurt people. Each member has a card. A door reads the card and opens if this person may enter. Some rooms need a safety course.

        A member opens about 8 doors a day, most of them between 17:00 and 19:00. A door writes 100 bytes for each attempt, and the workshop keeps this for 90 days.
        """,
        "people": 300, "per_day": 8, "peak": 30, "bytes": 100, "days": 90,
        "ask": [
            "What must a door do without power, and what without a network? Is the answer the same for the way out?",
            "How soon must a lost card stop working?",
            "Who may change permissions, and who can check later what was changed?",
            "Why 90 days? Who reads the entries, and for what reason?",
            "How long may somebody stand in front of a door before it reacts?",
        ],
        "simplest": """
        Less than one attempt a second, and 22 MB in three months. Every number here is tiny. The difficult requirement is that doors work when the network does not.

        Each door has a small computer with its own list: card number, allowed until, courses. It decides alone, in a few milliseconds. One central program holds the true list. Every five minutes each door fetches the changes and hands over its entries.

        Without a network a door uses its last list. A person can always go out without a card, by mechanics and not by software.

        The list on a door contains card numbers and permissions, but no names. If a door computer is stolen, it tells the thief little.
        """,
        "twist": """
        On Saturday a member loses a card and reports it within ten minutes. The office blocks the card. On Sunday the card opens the room with the saws.

        The network cable to that room had been unplugged since Friday. The board now decides: “A blocked card must stop working everywhere within one minute, also when a door is offline.”
        """,
        "broke": [
            c("A list that is a little old does no harm", True, "It was fine for new members, who could wait. For a blocked card, the age of the list is the danger."),
            c("A door can work alone and still follow every central decision at once", True, "Without a connection the door cannot know about the new decision. The board has to choose for each room: stay open to old lists, or stay shut after a minute of silence."),
            c("300 members are too many for the memory of a door", False, "300 entries of 100 bytes are 30 kB."),
            c("The office was too slow", False, "The card was blocked in time. The message did not reach the door."),
        ],
        "review": [
            "What does each door do after one minute, one day and one week without a connection?",
            "Who notices that a door has been offline since Friday, and how?",
            "Can everybody leave the building during a fire, in each of these states?",
            "Is it possible to see from the entries when a certain member came and went? Who may look?",
            "Did you write down the conflict in the board's rule instead of promising both?",
        ],
    },
    {
        "id": "brief-club-chat",
        "title": "A chat for sports clubs",
        "brief": """
        40,000 members of small sports clubs want to write to their team without using a private phone number. A member sends 25 messages a day, with 300 bytes each. After matches there are 8 times as many as on average. Messages stay for a year.

        A team has 30 members on average. The capacity table counts messages that are *sent*. Think about what else has to be counted.
        """,
        "people": 40000, "per_day": 25, "peak": 8, "bytes": 300, "days": 365,
        "ask": [
            "Must a message arrive within a second, or is it enough to see it when opening the app?",
            "Does everybody have to see messages in the same order?",
            "What can a member still read after leaving a team?",
            "Who may delete a message, and for whom does it disappear?",
            "Many members are children. Who is responsible when somebody is insulted?",
        ],
        "simplest": """
        One server and one database. About 93 messages a second are stored at the peak, and 110 GB in a year.

        Each message goes to 30 people, so 93 messages mean about 2,800 deliveries a second. This is the number that decides, and it was not in the table. Each message is stored only once, with team, running number, author, time and text. A phone remembers the last number it has seen and asks for everything after it.

        A phone that is open keeps a connection and receives a short hint: “team 812 has something new”. A lost hint is harmless, because the phone also asks when it is opened. So the hint needs no guarantee, and the stored message is the truth.

        The running number is given by the database for each team. This is the common order, and it is independent of the clocks in the phones.
        """,
        "twist": """
        The regional association joins and creates a single team for announcements with 6,000 members. At 20:15 it writes “All matches tomorrow are cancelled”. The phones of all 6,000 receive the hint within a second and ask for the message.

        For two minutes the chat stands still for all teams. After that, 400 people answer in the same team.
        """,
        "broke": [
            c("Teams are small, so one message causes few deliveries", True, "With 30 members a message was a small job. With 6,000 it is 200 times as large, and 400 answers make 2.4 million deliveries."),
            c("One team cannot disturb another", True, "All teams share one server and one line of work. A very large job in that line makes everybody wait. Spread the hints over a minute and limit the share of one team."),
            c("110 GB for a year is too little", False, "One announcement is still 300 bytes. Nothing changes in the storage."),
            c("The running number for each team", False, "The order is right. It is the number of readers that hurts."),
        ],
        "review": [
            "Did you count deliveries, or only messages?",
            "Is the hint allowed to get lost? Show that nothing is missing afterwards.",
            "Should 6,000 people be able to answer an announcement at all? That is a question about the product.",
            "What happens when a phone has been off for three weeks?",
            "How does a member report a message, and who sees the report?",
        ],
    },
    {
        "id": "brief-medicine-times",
        "title": "Medicine at eight, every day",
        "brief": """
        An app reminds 60,000 people to take their medicine, three times a day. The most popular time is 08:00. A third of all reminders is due then and should arrive within five minutes. That makes 200 a second, or 96 times the average.

        For each reminder the program stores whether it was sent and confirmed, 250 bytes for 90 days. All users live in one country.
        """,
        "people": 60000, "per_day": 3, "peak": 96, "bytes": 250, "days": 90,
        "ask": [
            "What is worse here: no reminder, or two reminders?",
            "Could the phone remind by itself, without a server?",
            "Must a relative be told when nobody confirms? After how long?",
            "What do we do with a reminder that is an hour late? For some medicines late is worse than never.",
            "Who may see which medicine somebody takes?",
        ],
        "simplest": """
        First question: is a server needed at all? The phone knows the plan and can remind on its own, also in a cellar without a network. So the phone does the reminding. The server keeps a copy of the plan for a new phone, and it receives the confirmations.

        Now the 200 a second are confirmations, and they may arrive a few minutes late without harm. One server with one database is enough. 90 days make 4 GB.

        The server has one duty of its own: if a confirmation is missing 60 minutes after the planned time, it writes to the relative who was chosen. For this it reads a table of open doses once a minute, ordered by time.

        The text on the locked screen says “It is time”. It does not name the medicine.
        """,
        "twist": """
        The server stores the next dose as a moment in world time: 07:00 UTC, which is 08:00 on the clock at home. It has been like this since the autumn.

        On the last Sunday in March the clocks go forward by an hour. Now 07:00 UTC is 09:00 at home. People still take their medicine at 08:00, the server finds no dose that fits, and relatives receive false alarms. In the same week a user flies to a place four hours away and writes: “What does *eight o'clock* mean now?”
        """,
        "broke": [
            c("Eight o'clock at home is always the same moment in world time", True, "It changes twice a year. Store the wish as it was meant, 08:00 and the name of the time zone, and compute the next moment from it each day."),
            c("Users stay in one time zone", True, "People travel. For some medicines the hours between doses matter, for others the time of day. The app cannot guess, so the plan needs a field for it."),
            c("The server's clock is exact", False, "It is. The moment was stored correctly and stands for the wrong wish."),
            c("One server is enough", False, "The load has not changed. More servers would send the same false alarms."),
        ],
        "review": [
            "What happens to a dose at 02:30 in the night when that hour does not exist?",
            "And in the night when it exists twice?",
            "Can a relative tell “not taken” from “phone switched off”?",
            "What does somebody learn who finds the phone on a table?",
            "Did you decide what late means, and did somebody with medical knowledge agree?",
        ],
    },
]
