"""Rich curriculum, listening, examination, and video seed data for SpeakPro AI."""

from __future__ import annotations

LESSONS_SEED = [
    # ==================== BEGINNER (8 lessons) ====================
    {
        "level": "Beginner",
        "module_order": 1,
        "title": "English Alphabets and Basic Words",
        "objectives": [
            "Recognize all 26 English letters in uppercase and lowercase.",
            "Distinguish vowels (A, E, I, O, U) from the 21 consonants.",
            "Build and pronounce everyday starter words clearly.",
        ],
        "explanation": (
            "The English alphabet has 26 letters. Five letters—A, E, I, O, and U—are vowels, "
            "and the remaining 21 letters are consonants. Almost every English syllable needs at least one vowel sound. "
            "Learning clear letter sounds (phonics) helps you read new words and speak with confidence."
        ),
        "tamil_explanation": (
            "ஆங்கில எழுத்துக்களில் மொத்தம் 26 எழுத்துக்கள் உள்ளன. இதில் A, E, I, O, U ஆகிய 5 எழுத்துக்கள் "
            "உயிரெழுத்துக்கள் (Vowels). மீதமுள்ள 21 எழுத்துக்கள் மெய்யெழுத்துக்கள் (Consonants). "
            "ஒவ்வொரு ஆங்கிலச் சொல்லையும் சரியாக உச்சரிக்க எழுத்துக்களின் ஒலியை (Phonics) அறிந்து கொள்வது அவசியம்."
        ),
        "examples": [
            {"english": "A - Apple | B - Book | C - Cat | D - Door", "tamil": "ஆப்பிள் | புத்தகம் | பூனை | கதவு", "note": "Everyday concrete nouns starting with A-D"},
            {"english": "E - Egg | I - Ink | O - Orange | U - Umbrella", "tamil": "முட்டை | மை | ஆரஞ்சு | குடை", "note": "Words starting with vowel letters"},
            {"english": "Good morning! Please open your book.", "tamil": "காலை வணக்கம்! தயவுசெய்து உங்கள் புத்தகத்தைத் திறக்கவும்.", "note": "Simple classroom starter sentence"},
        ],
        "practice_activities": [
            {
                "prompt": "Which group contains ONLY English vowels?",
                "options": ["A, E, I, O, U", "A, B, C, D, E", "I, O, U, Y, Z", "B, C, D, F, G"],
                "answer": "A, E, I, O, U",
                "explanation": "English has 5 standard vowel letters: A, E, I, O, and U.",
            },
            {
                "prompt": "How many total letters are in the English alphabet?",
                "options": ["24", "25", "26", "28"],
                "answer": "26",
                "explanation": "There are 26 letters: 5 vowels and 21 consonants.",
            },
            {
                "prompt": "Which word begins with a consonant sound?",
                "options": ["Apple", "Orange", "Book", "Umbrella"],
                "answer": "Book",
                "explanation": "'Book' starts with the consonant 'B'.",
            },
        ],
        "xp_reward": 50,
    },
    {
        "level": "Beginner",
        "module_order": 2,
        "title": "Basic Sentence Formation",
        "objectives": [
            "Understand the standard English Subject + Verb + Object (SVO) word order.",
            "Form simple affirmative, negative, and question sentences.",
            "Avoid common subject-verb agreement errors.",
        ],
        "explanation": (
            "Most English statements follow the Subject + Verb + Object (SVO) pattern. "
            "Unlike Tamil, where the verb usually comes at the end of the sentence, English places the verb right after the subject. "
            "Example: 'I (Subject) drink (Verb) water (Object).'"
        ),
        "tamil_explanation": (
            "ஆங்கிலத்தில் ஒரு சாதாரண வாக்கியம் Subject (எழுவாய்) + Verb (வினைச்சொல்) + Object (செயப்படுபொருள்) என்ற "
            "வரிசையில் அமையும். தமிழில் வினைச்சொல் வாக்கியத்தின் இறுதியில் வரும் ('நான் தண்ணீர் குடிக்கிறேன்'), "
            "ஆனால் ஆங்கிலத்தில் வினைச்சொல் நடுவில் வரும் ('I drink water')."
        ),
        "examples": [
            {"english": "She reads a newspaper every morning.", "tamil": "அவள் தினமும் காலையில் செய்தித்தாள் படிக்கிறாள்.", "note": "Subject (She) + Verb (reads) + Object (a newspaper)"},
            {"english": "They do not like loud noise.", "tamil": "அவர்களுக்கு சத்தம் பிடிக்காது.", "note": "Negative sentence using 'do not'"},
            {"english": "Do you speak English at home?", "tamil": "நீங்கள் வீட்டில் ஆங்கிலம் பேசுவீர்களா?", "note": "Question using auxiliary 'Do'"},
        ],
        "practice_activities": [
            {
                "prompt": "Choose the grammatically correct sentence order:",
                "options": ["I English learn.", "Learn I English.", "I learn English.", "English I learn."],
                "answer": "I learn English.",
                "explanation": "English follows Subject (I) + Verb (learn) + Object (English).",
            },
            {
                "prompt": "Which sentence has correct subject-verb agreement?",
                "options": ["He play cricket.", "He plays cricket.", "He playing cricket.", "He are play cricket."],
                "answer": "He plays cricket.",
                "explanation": "With singular third-person subjects (he, she, it), add -s to the present simple verb.",
            },
        ],
        "xp_reward": 50,
    },
    {
        "level": "Beginner",
        "module_order": 3,
        "title": "Parts of Speech",
        "objectives": [
            "Identify the 8 core parts of speech in English sentences.",
            "Recognize nouns, pronouns, verbs, adjectives, and adverbs in context.",
            "Use prepositions and conjunctions to connect ideas clearly.",
        ],
        "explanation": (
            "Every English word plays a specific role in a sentence. The 8 main parts of speech are: "
            "Noun (naming word), Pronoun (replaces a noun), Verb (action/state), Adjective (describes a noun), "
            "Adverb (describes a verb/adjective), Preposition (shows relation/place/time), Conjunction (joins words/clauses), and Interjection (expresses emotion)."
        ),
        "tamil_explanation": (
            "ஆங்கில இலக்கணத்தில் சொற்கள் அவற்றின் செயல்பாட்டைப் பொறுத்து 8 வகைகளாகப் பிரிக்கப்படுகின்றன: "
            "Noun (பெயர்ச்சொல்), Pronoun (பிரதிபெயர்ச்சொல்), Verb (வினைச்சொல்), Adjective (பெயரடை), "
            "Adverb (வினையடை), Preposition (முன்னிடைச்சொல்), Conjunction (இணைப்புச்சொல்), Interjection (வியப்பிடைச்சொல்)."
        ),
        "examples": [
            {"english": "The clever student answered quickly.", "tamil": "புத்திசாலி மாணவர் விரைவாகப் பதிலளித்தார்.", "note": "clever = Adjective, student = Noun, answered = Verb, quickly = Adverb"},
            {"english": "The laptop is on the table, and the notebook is beside it.", "tamil": "மடிக்கணினி மேசையின் மேல் உள்ளது, குறிப்பேடு அதன் அருகில் உள்ளது.", "note": "on / beside = Prepositions, and = Conjunction"},
        ],
        "practice_activities": [
            {
                "prompt": "In 'She spoke politely to the teacher', what part of speech is 'politely'?",
                "options": ["Noun", "Adjective", "Adverb", "Preposition"],
                "answer": "Adverb",
                "explanation": "'Politely' describes how she spoke (modifying the verb 'spoke'), so it is an adverb.",
            },
            {
                "prompt": "Identify the conjunction in: 'I wanted to call you, but my phone battery died.'",
                "options": ["wanted", "call", "but", "died"],
                "answer": "but",
                "explanation": "'But' joins two contrasting clauses.",
            },
        ],
        "xp_reward": 50,
    },
    {
        "level": "Beginner",
        "module_order": 4,
        "title": "Articles (A, An, The)",
        "objectives": [
            "Choose correctly between 'a' and 'an' based on sound, not just spelling.",
            "Know when to use the definite article 'the' for specific nouns.",
            "Recognize common cases where no article is needed.",
        ],
        "explanation": (
            "'A' and 'an' are indefinite articles used before singular countable nouns when mentioned for the first time. "
            "Use 'a' before a consonant SOUND (a book, a university) and 'an' before a vowel SOUND (an apple, an hour). "
            "Use 'the' when referring to something specific, unique, or already mentioned."
        ),
        "tamil_explanation": (
            "'A' மற்றும் 'An' என்பவை ஒருமைப் பெயர்ச்சொற்களுக்கு முன் பயன்படுத்தப்படும் பொதுவான சுட்டுச்சொற்கள் (Indefinite Articles). "
            "உயிரெழுத்து ஒலிக்கு முன் 'an' (an apple, an honest man) மற்றும் மெய்யெழுத்து ஒலிக்கு முன் 'a' (a pen, a university) பயன்படுத்தவும். "
            "குறிப்பிட்ட அல்லது ஏற்கனவே அறிமுகமான பொருளைக் குறிக்க 'the' பயன்படுத்தவும்."
        ),
        "examples": [
            {"english": "She bought an umbrella and a raincoat.", "tamil": "அவள் ஒரு குடையையும் ஒரு மழைக்கோட்டையும் வாங்கினாள்.", "note": "umbrella starts with vowel sound /ʌ/, raincoat starts with /r/"},
            {"english": "He waited for an hour at the bus stop.", "tamil": "அவர் பேருந்து நிறுத்தத்தில் ஒரு மணி நேரம் காத்திருந்தார்.", "note": "'hour' has silent 'h' -> vowel sound -> 'an hour'"},
            {"english": "The sun rises in the east.", "tamil": "சூரியன் கிழக்கில் உதிக்கிறது.", "note": "Unique things take 'the'"},
        ],
        "practice_activities": [
            {
                "prompt": "Fill in the blank: 'My sister is ___ honest doctor.'",
                "options": ["a", "an", "the", "no article"],
                "answer": "an",
                "explanation": "'Honest' begins with a silent 'h', so its first sound is a vowel sound -> 'an honest'.",
            },
            {
                "prompt": "Fill in the blank: 'He studies at ___ university in Chennai.'",
                "options": ["a", "an", "the", "no article"],
                "answer": "a",
                "explanation": "'University' starts with a 'yoo' (/j/) consonant sound, so we use 'a university'.",
            },
        ],
        "xp_reward": 50,
    },
    {
        "level": "Beginner",
        "module_order": 5,
        "title": "Pronouns",
        "objectives": [
            "Use subject, object, and possessive pronouns accurately.",
            "Avoid repeating nouns awkwardly in conversation.",
            "Distinguish between 'its' (possessive) and 'it's' (it is).",
        ],
        "explanation": (
            "Pronouns replace nouns so sentences sound natural. Subject pronouns (I, you, he, she, it, we, they) perform the action. "
            "Object pronouns (me, you, him, her, it, us, them) receive the action. "
            "Possessive pronouns/adjectives show ownership (my/mine, your/yours, his, her/hers, their/theirs)."
        ),
        "tamil_explanation": (
            "பெயர்ச்சொல்லுக்குப் பதிலாகப் பயன்படுத்தப்படும் சொல் பிரதிபெயர்ச்சொல் (Pronoun) ஆகும். "
            "செயலைச் செய்பவர்: I, You, He, She, It, We, They. "
            "செயலைப் பெறுபவர்: me, you, him, her, it, us, them. "
            "உரிமையைக் குறிப்பவை: my/mine, your/yours, their/theirs."
        ),
        "examples": [
            {"english": "Arun is my friend. He helps me every day.", "tamil": "அருண் என் நண்பன். அவன் எனக்கு தினமும் உதவுகிறான்.", "note": "'He' replaces Arun; 'me' is the object pronoun"},
            {"english": "This notebook is mine, and that bag is yours.", "tamil": "இந்த நோட்டுப் புத்தகம் என்னுடையது, அந்தப் பை உன்னுடையது.", "note": "Possessive pronouns stand alone without a noun"},
        ],
        "practice_activities": [
            {
                "prompt": "Choose the correct pronoun: 'Please send the file to Priya and ___.'",
                "options": ["I", "me", "my", "mine"],
                "answer": "me",
                "explanation": "After a preposition like 'to', use the object pronoun 'me'.",
            },
            {
                "prompt": "Choose the correct option: 'The dog wagged ___ tail happily.'",
                "options": ["it's", "its", "it", "its'"],
                "answer": "its",
                "explanation": "'Its' shows possession; 'it's' means 'it is'.",
            },
        ],
        "xp_reward": 50,
    },
    {
        "level": "Beginner",
        "module_order": 6,
        "title": "Basic Tenses",
        "objectives": [
            "Use Simple Present for habits and general truths.",
            "Use Simple Past for completed past actions.",
            "Use Simple Future (will / going to) for plans and predictions.",
        ],
        "explanation": (
            "Tense shows the time of an action. "
            "1) Simple Present: I walk / She walks (daily habits, facts). "
            "2) Simple Past: I walked / She went (finished events yesterday, last week). "
            "3) Simple Future: I will walk / She is going to study (actions that will happen later)."
        ),
        "tamil_explanation": (
            "காலம் (Tense) என்பது ஒரு செயல் எப்போது நடந்தது என்பதைக் குறிக்கிறது. "
            "1) Simple Present (நிகழ்காலம்): வழக்கமான செயல்கள் & உண்மைகள் (I read daily). "
            "2) Simple Past (இறந்தகாலம்): முடிந்த செயல்கள் (I read yesterday). "
            "3) Simple Future (எதிர்காலம்): இனி நடக்கப்போகும் செயல்கள் (I will read tomorrow)."
        ),
        "examples": [
            {"english": "I drink tea every morning.", "tamil": "நான் தினமும் காலையில் தேநீர் குடிக்கிறேன்.", "note": "Simple Present habit"},
            {"english": "We visited Madurai last weekend.", "tamil": "கடந்த வார இறுதியில் நாங்கள் மதுரைக்குச் சென்றோம்.", "note": "Simple Past finished event"},
            {"english": "She will call you tomorrow evening.", "tamil": "அவள் நாளை மாலை உன்னை அழைப்பாள்.", "note": "Simple Future"},
        ],
        "practice_activities": [
            {
                "prompt": "Complete: 'Yesterday, Karthik ___ a new bicycle.'",
                "options": ["buys", "buy", "bought", "will buy"],
                "answer": "bought",
                "explanation": "'Yesterday' indicates a finished past action, so use Simple Past 'bought'.",
            },
            {
                "prompt": "Complete: 'The train ___ at 6:30 AM tomorrow.'",
                "options": ["will arrive", "arrived", "arriving", "was arrive"],
                "answer": "will arrive",
                "explanation": "'Tomorrow' requires the future form 'will arrive'.",
            },
        ],
        "xp_reward": 60,
    },
    {
        "level": "Beginner",
        "module_order": 7,
        "title": "Daily Conversations",
        "objectives": [
            "Greet people politely at different times of day.",
            "Ask common everyday questions at home, college, or shops.",
            "Respond naturally with polite expressions like 'Excuse me' and 'Thank you'.",
        ],
        "explanation": (
            "Everyday English relies on short, polite, clear phrases. Learning ready-to-use expressions for greetings, "
            "requests ('Could you please...?'), apologies ('I'm sorry for the delay'), and small talk helps you speak smoothly without translating word by word."
        ),
        "tamil_explanation": (
            "அன்றாட உரையாடலில் சிறிய, மரியாதையான சொற்றொடர்கள் மிகவும் பயனுள்ளதாக இருக்கும். "
            "வாழ்த்துகள், உதவி கேட்டல் ('Could you please...?'), மன்னிப்பு கேட்டல் ('Excuse me / I'm sorry') "
            "போன்றவற்றைப் பயிற்சி செய்தால் தயக்கமின்றி பேச முடியும்."
        ),
        "examples": [
            {"english": "Excuse me, could you tell me the way to the library?", "tamil": "மன்னிக்கவும், நூலகத்திற்குச் செல்லும் வழியைச் சொல்ல முடியுமா?", "note": "Polite request to a stranger"},
            {"english": "How is your day going so far? — Pretty good, thank you!", "tamil": "இன்று உங்கள் நாள் எப்படிப் போகிறது? — நன்றாகப் போகிறது, நன்றி!", "note": "Friendly greeting & reply"},
        ],
        "practice_activities": [
            {
                "prompt": "What is the politest way to ask someone to repeat what they said?",
                "options": ["Say again!", "What?", "Could you please repeat that?", "Tell fast."],
                "answer": "Could you please repeat that?",
                "explanation": "'Could you please repeat that?' is polite and natural in all situations.",
            },
            {
                "prompt": "How do you reply politely when someone says 'Thank you for your help'?",
                "options": ["No problem, you're welcome!", "Okay go.", "Give me money.", "Why thanks?"],
                "answer": "No problem, you're welcome!",
                "explanation": "'You're welcome!' or 'My pleasure!' is the standard polite reply.",
            },
        ],
        "xp_reward": 50,
    },
    {
        "level": "Beginner",
        "module_order": 8,
        "title": "Self Introduction",
        "objectives": [
            "Introduce your name, hometown, education, and interests clearly.",
            "Structure a confident 30-second introduction.",
            "Avoid common mistakes like 'Myself Ravi' instead of 'I am Ravi'.",
        ],
        "explanation": (
            "A clear self-introduction follows 4 steps: (1) Greeting, (2) Name & Location, (3) Education/Work, and (4) Hobbies/Goals. "
            "Always say 'I am [Name]' or 'My name is [Name]'—never 'Myself [Name]'."
        ),
        "tamil_explanation": (
            "சுய அறிமுகம் (Self Introduction) 4 பகுதிகளாக இருக்கலாம்: 1) வணக்கம், 2) பெயர் & ஊர், 3) கல்வி அல்லது வேலை, 4) விருப்பங்கள் & இலக்கு. "
            "'Myself Karthik' என்று சொல்லக்கூடாது; 'I am Karthik' அல்லது 'My name is Karthik' என்பதே சரியானது."
        ),
        "examples": [
            {
                "english": "Good morning! My name is Ananya. I am from Coimbatore, and I am currently studying Computer Science. In my free time, I enjoy reading and improving my English communication.",
                "tamil": "காலை வணக்கம்! என் பெயர் அனன்யா. நான் கோயம்புத்தூரைச் சேர்ந்தவர், தற்போது கணினி அறிவியல் படிக்கிறேன். ஓய்வு நேரத்தில் புத்தகம் படிப்பதும் ஆங்கிலத் தொடர்புத் திறனை வளர்ப்பதும் எனக்குப் பிடிக்கும்.",
                "note": "Complete beginner-friendly introduction",
            }
        ],
        "practice_activities": [
            {
                "prompt": "Which sentence is grammatically correct for introducing yourself?",
                "options": ["Myself Deepak.", "I am Deepak.", "Me Deepak is.", "I myself Deepak."],
                "answer": "I am Deepak.",
                "explanation": "Never start an introduction with 'Myself'. Use 'I am...' or 'My name is...'.",
            },
            {
                "prompt": "Which sentence correctly describes a hobby?",
                "options": ["I am like music.", "I enjoy listening to music.", "My hobby are music.", "I liking music."],
                "answer": "I enjoy listening to music.",
                "explanation": "'Enjoy' is followed by a noun or -ing verb (gerund): 'enjoy listening'.",
            },
        ],
        "xp_reward": 60,
    },
    # ==================== INTERMEDIATE (7 lessons) ====================
    {
        "level": "Intermediate",
        "module_order": 1,
        "title": "All Important Tenses",
        "objectives": [
            "Master Continuous, Perfect, and Perfect Continuous tenses.",
            "Choose accurately between Simple Past and Present Perfect.",
            "Express ongoing actions with durations using 'since' and 'for'.",
        ],
        "explanation": (
            "Beyond basic tenses, fluent speakers rely on: "
            "• Present Continuous (am/is/are + V-ing): action happening right now. "
            "• Present Perfect (has/have + V3): past action connected to now ('I have finished the report'). "
            "• Past Continuous (was/were + V-ing): action in progress at a past time. "
            "• Present Perfect Continuous (has/have been + V-ing): started in the past and still continuing ('I have been learning English for two years')."
        ),
        "tamil_explanation": (
            "சரளமாகப் பேச Continuous மற்றும் Perfect காலங்கள் மிக முக்கியம். "
            "• Present Continuous: இப்போது நடந்து கொண்டிருக்கும் செயல் (I am speaking). "
            "• Present Perfect: சற்று முன் முடிந்த அல்லது நிகழ்காலத்துடன் தொடர்புடைய செயல் (I have completed). "
            "• Present Perfect Continuous: கடந்த காலத்தில் தொடங்கி இப்போதும் தொடரும் செயல் ('since' குறிப்பிட்ட நேரத்திற்கும், 'for' கால அளவிற்கும் பயன்படும்)."
        ),
        "examples": [
            {"english": "She has worked at this company since 2023.", "tamil": "அவள் 2023 முதல் இந்த நிறுவனத்தில் வேலை செய்து வருகிறாள்.", "note": "Present Perfect with 'since' + starting point"},
            {"english": "They were discussing the project when the manager arrived.", "tamil": "மேலாளர் வந்தபோது அவர்கள் திட்டத்தைப் பற்றி விவாதித்துக் கொண்டிருந்தார்கள்.", "note": "Past Continuous interrupted by Simple Past"},
        ],
        "practice_activities": [
            {
                "prompt": "Choose the right word: 'I have been practicing English ___ three months.'",
                "options": ["since", "for", "from", "during"],
                "answer": "for",
                "explanation": "Use 'for' with a duration of time (three months) and 'since' with a starting point (January, 2024).",
            },
            {
                "prompt": "Choose the correct Present Perfect sentence:",
                "options": ["She has finish her homework.", "She have finished her homework.", "She has finished her homework.", "She finished have her homework."],
                "answer": "She has finished her homework.",
                "explanation": "Singular subject 'She' takes 'has' + past participle 'finished'.",
            },
        ],
        "xp_reward": 70,
    },
    {
        "level": "Intermediate",
        "module_order": 2,
        "title": "Active and Passive Voice",
        "objectives": [
            "Convert sentences cleanly between Active and Passive voice.",
            "Know when Passive voice is preferred (reports, formal notices, process descriptions).",
            "Maintain the correct tense when changing voice.",
        ],
        "explanation": (
            "In Active voice, the subject performs the action ('The team completed the project'). "
            "In Passive voice, the object becomes the focus ('The project was completed by the team'). "
            "Passive structure: [Subject] + [be verb in matching tense] + [Past Participle V3]."
        ),
        "tamil_explanation": (
            "Active Voice (செய்வினை)-இல் செயலைச் செய்பவர் முக்கியத்துவம் பெறுவார். "
            "Passive Voice (செயப்பாட்டு வினை)-இல் செயல் அல்லது பொருள் முக்கியத்துவம் பெறும். "
            "அறிவியல், அலுவலக அறிக்கைகள் மற்றும் செய்திகளில் Passive Voice அதிகம் பயன்படுகிறது."
        ),
        "examples": [
            {"english": "Active: The teacher praised the student. -> Passive: The student was praised by the teacher.", "tamil": "ஆசிரியர் மாணவரைப் பாராட்டினார். -> மாணவர் ஆசிரியரால் பாராட்டப்பட்டார்.", "note": "Past simple passive: was/were + V3"},
            {"english": "Active: They will announce the results tomorrow. -> Passive: The results will be announced tomorrow.", "tamil": "அவர்கள் நாளை முடிவுகளை அறிவிப்பார்கள். -> முடிவுகள் நாளை அறிவிக்கப்படும்.", "note": "Future passive: will be + V3"},
        ],
        "practice_activities": [
            {
                "prompt": "Convert to Passive Voice: 'Ravi writes a letter.'",
                "options": ["A letter is written by Ravi.", "A letter was written by Ravi.", "A letter is writing by Ravi.", "Ravi is written a letter."],
                "answer": "A letter is written by Ravi.",
                "explanation": "Simple Present Active ('writes') converts to 'is/are + past participle' -> 'is written'.",
            },
            {
                "prompt": "Identify the passive sentence:",
                "options": ["The chef cooked dinner.", "Dinner was cooked by the chef.", "The chef is cooking dinner.", "The chef will cook dinner."],
                "answer": "Dinner was cooked by the chef.",
                "explanation": "'was cooked' (be + V3) marks Passive Voice.",
            },
        ],
        "xp_reward": 70,
    },
    {
        "level": "Intermediate",
        "module_order": 3,
        "title": "Direct and Indirect Speech",
        "objectives": [
            "Report what someone else said without quoting word for word.",
            "Shift tenses, pronouns, and time expressions accurately in Indirect Speech.",
            "Report statements, questions, and polite requests.",
        ],
        "explanation": (
            "Direct speech quotes the exact words inside quotation marks: Meera said, \"I am busy today.\" "
            "Indirect (reported) speech conveys the message without quotes: Meera said that she was busy that day. "
            "When the reporting verb is in the past ('said'), present verbs shift one step back (is -> was, will -> would, can -> could), and 'today' becomes 'that day'."
        ),
        "tamil_explanation": (
            "ஒருவர் கூறியதை அப்படியே மேற்கோள் குறியுடன் சொல்வது Direct Speech (நேர்க்கூற்று). "
            "அவர் கூறிய கருத்தை நம் சொற்களில் மாற்றிச் சொல்வது Indirect Speech (அயற்கூற்று). "
            "கடந்த காலத்தில் ('said') சொல்லும்போது நிகழ்கால வினைச்சொற்கள் இறந்தகாலமாகவும், 'today' என்பது 'that day' ஆகவும் மாறும்."
        ),
        "examples": [
            {"english": "Direct: He said, \"I will call you tomorrow.\" -> Indirect: He said that he would call me the next day.", "tamil": "அவன், \"நான் நாளை உன்னை அழைப்பேன்\" என்றான். -> அவன் மறுநாள் என்னை அழைப்பதாகக் கூறினான்.", "note": "'will' -> 'would', 'tomorrow' -> 'the next day'"},
            {"english": "Direct: She asked, \"Where do you live?\" -> Indirect: She asked where I lived.", "tamil": "அவள், \"நீ எங்கே வசிக்கிறாய்?\" என்று கேட்டாள். -> நான் எங்கே வசிக்கிறேன் என்று அவள் கேட்டாள்.", "note": "Reported questions use statement word order (no 'do/did')"},
        ],
        "practice_activities": [
            {
                "prompt": "Convert to Indirect Speech: He said, \"I am learning Python.\"",
                "options": ["He said that he was learning Python.", "He said that I am learning Python.", "He said that he is learning Python.", "He says he learned Python."],
                "answer": "He said that he was learning Python.",
                "explanation": "'I' shifts to 'he' and 'am learning' shifts to 'was learning'.",
            },
            {
                "prompt": "In indirect speech, 'tomorrow' usually changes to:",
                "options": ["yesterday", "the next day", "that night", "last week"],
                "answer": "the next day",
                "explanation": "Time expressions shift in reported speech: tomorrow -> the next day / the following day.",
            },
        ],
        "xp_reward": 70,
    },
    {
        "level": "Intermediate",
        "module_order": 4,
        "title": "Vocabulary Improvement",
        "objectives": [
            "Replace repetitive basic words with precise synonyms.",
            "Learn high-frequency collocations (words that naturally go together).",
            "Use prefixes and suffixes to decode unfamiliar words.",
        ],
        "explanation": (
            "Growing your vocabulary is not just memorizing isolated words—it is learning word partnerships (collocations) and context. "
            "For example, we say 'make a decision' (not 'do a decision') and 'heavy rain' (not 'strong rain'). "
            "Upgrading words like 'very good' -> 'excellent' or 'very tired' -> 'exhausted' makes your speech sharper."
        ),
        "tamil_explanation": (
            "சொற்களஞ்சியத்தை வளர்க்கும்போது, எந்தச் சொற்கள் இயல்பாக இணைந்து வரும் (Collocations) என்பதைக் கற்பது முக்கியம். "
            "உதாரணமாக, 'do a mistake' அல்ல, 'make a mistake' என்பதே சரி. "
            "மேலும் 'very good' என்பதற்குப் பதிலாக 'excellent' போன்ற துல்லியமான சொற்களைப் பயன்படுத்தப் பழகுங்கள்."
        ),
        "examples": [
            {"english": "Instead of 'very important' -> crucial / essential", "tamil": "மிக முக்கியமான -> அவசியமான / இன்றியமையாத", "note": "Precision upgrade"},
            {"english": "Collocations: make progress, take responsibility, pay attention", "tamil": "முன்னேற்றம் அடைதல், பொறுப்பேற்றல், கவனம் செலுத்துதல்", "note": "Natural verb + noun pairs"},
        ],
        "practice_activities": [
            {
                "prompt": "Which collocation is natural in English?",
                "options": ["do a decision", "make a decision", "take a mistake", "give attentionly"],
                "answer": "make a decision",
                "explanation": "In English, 'make' pairs naturally with 'decision' and 'mistake'.",
            },
            {
                "prompt": "What is a strong synonym for 'very tired'?",
                "options": ["exhausted", "energetic", "eager", "elevated"],
                "answer": "exhausted",
                "explanation": "'Exhausted' means extremely tired.",
            },
        ],
        "xp_reward": 65,
    },
    {
        "level": "Intermediate",
        "module_order": 5,
        "title": "Paragraph Writing",
        "objectives": [
            "Write structured paragraphs using Topic Sentence + Supporting Details + Conclusion.",
            "Connect sentences smoothly with transition words (However, Moreover, Therefore).",
            "Maintain one clear central idea per paragraph.",
        ],
        "explanation": (
            "A well-crafted paragraph acts like a mini-essay: "
            "1) Topic Sentence: states the main point. "
            "2) Supporting Sentences: give reasons, facts, or examples. "
            "3) Concluding Sentence: wraps up the idea. "
            "Use transition words like 'First', 'In addition', 'However', and 'As a result' to guide your reader."
        ),
        "tamil_explanation": (
            "ஒரு சிறந்த பத்தி (Paragraph) மூன்று பகுதிகளைக் கொண்டிருக்கும்: "
            "1) மையக் கருத்து வாக்கியம் (Topic Sentence), 2) விளக்கமும் உதாரணங்களும் (Supporting Details), 3) முடிவு வாக்கியம் (Conclusion). "
            "'However', 'Moreover', 'Therefore' போன்ற இணைப்புச் சொற்கள் பத்தியை அழகாக இணைக்கும்."
        ),
        "examples": [
            {
                "english": "Reading English daily builds lasting fluency. First, it exposes you to natural sentence patterns in context. Moreover, encountering new words repeatedly helps you remember them without rote memorization. Therefore, even fifteen minutes of daily reading can transform your communication.",
                "tamil": "தினமும் ஆங்கிலம் படிப்பது நிலையான சரளத்தை உருவாக்கும்...",
                "note": "Clear Topic -> Supporting points ('First', 'Moreover') -> Conclusion ('Therefore')",
            }
        ],
        "practice_activities": [
            {
                "prompt": "Which transition word best introduces a contrasting point?",
                "options": ["Moreover", "However", "Therefore", "For example"],
                "answer": "However",
                "explanation": "'However' signals contrast; 'Moreover' adds support; 'Therefore' shows result.",
            },
            {
                "prompt": "What is the role of a topic sentence in a paragraph?",
                "options": ["To introduce the main idea", "To list unrelated jokes", "To end the essay", "To replace punctuation"],
                "answer": "To introduce the main idea",
                "explanation": "A topic sentence clearly tells the reader what the paragraph is about.",
            },
        ],
        "xp_reward": 65,
    },
    {
        "level": "Intermediate",
        "module_order": 6,
        "title": "Conversation Practice",
        "objectives": [
            "Keep conversations flowing using follow-up questions.",
            "Agree, disagree, and express opinions politely.",
            "Handle phone calls and clarifying questions smoothly.",
        ],
        "explanation": (
            "Great conversationalists don't just answer 'Yes' or 'No'—they add a detail and ask a follow-up question (the Answer + Detail + Question rule). "
            "To disagree respectfully, soften your response: 'I see your point, though I think...' instead of 'You are wrong.'"
        ),
        "tamil_explanation": (
            "உரையாடலைத் தொடர்ந்து நடத்த 'Answer + Detail + Question' முறையைப் பயன்படுத்துங்கள். "
            "மாற்றுக் கருத்தை மரியாதையுடன் சொல்ல 'I see your point, however...' போன்ற சொற்றொடர்களைப் பயன்படுத்தவும்."
        ),
        "examples": [
            {"english": "A: Did you enjoy the workshop? B: Yes, I learned a lot about teamwork! Which session did you find most useful?", "tamil": "அ: பயிலரங்கு பிடித்திருந்ததா? ஆ: ஆம், குழுப்பணி பற்றி நிறைய கற்றுக்கொண்டேன்! உங்களுக்கு எந்த அமர்வு மிகவும் பயனுள்ளதாக இருந்தது?", "note": "Answer + Detail + Follow-up Question"},
        ],
        "practice_activities": [
            {
                "prompt": "Which phrase is best for politely disagreeing in a discussion?",
                "options": ["That makes no sense.", "You are totally wrong.", "I understand your view, though I look at it slightly differently.", "Be quiet and listen."],
                "answer": "I understand your view, though I look at it slightly differently.",
                "explanation": "Acknowledging the other person's perspective before sharing yours keeps discussions respectful.",
            }
        ],
        "xp_reward": 65,
    },
    {
        "level": "Intermediate",
        "module_order": 7,
        "title": "Workplace Communication",
        "objectives": [
            "Write concise, polite workplace emails and chat updates.",
            "Communicate status updates, delays, and requests professionally.",
            "Use professional tone without sounding stiff or rude.",
        ],
        "explanation": (
            "Workplace English values clarity, courtesy, and actionability. "
            "Use clear email subject lines, state your purpose in the first two lines, use bullet points for action items, "
            "and close politely ('Best regards', 'Looking forward to your feedback')."
        ),
        "tamil_explanation": (
            "அலுவலகத் தொடர்பில் தெளிவு, மரியாதை மற்றும் சுருக்கம் முக்கியம். "
            "மின்னஞ்சலில் தெளிவான Subject, முதல் வரியிலேயே நோக்கம், மற்றும் இறுதியில் 'Best regards' போன்ற மரியாதையான முடிவைப் பயன்படுத்தவும்."
        ),
        "examples": [
            {"english": "Hi Team, I wanted to share a quick update: the testing phase is complete, and the final report will be ready by 4 PM today. Please let me know if you have any questions.", "tamil": "அனைவருக்கும் வணக்கம், ஒரு சிறிய தகவல்: சோதனை கட்டம் முடிந்துவிட்டது, இறுதி அறிக்கை இன்று மாலை 4 மணிக்குள் தயாராகிவிடும்.", "note": "Clear, polite status update"},
        ],
        "practice_activities": [
            {
                "prompt": "Which email opening is most appropriate for a manager?",
                "options": ["Hey dude, check this.", "Dear Ms. Kavitha, I hope you are doing well.", "Yo, read fast.", "Give me leave today."],
                "answer": "Dear Ms. Kavitha, I hope you are doing well.",
                "explanation": "'Dear [Name]' followed by a polite greeting is standard professional etiquette.",
            }
        ],
        "xp_reward": 75,
    },
    # ==================== ADVANCED (8 lessons) ====================
    {
        "level": "Advanced",
        "module_order": 1,
        "title": "Professional Communication",
        "objectives": [
            "Adapt tone and register for executives, clients, and cross-functional teams.",
            "Deliver constructive feedback diplomatically using the SBI (Situation-Behavior-Impact) model.",
            "Handle difficult conversations with composure and clarity.",
        ],
        "explanation": (
            "Executive and professional communication balances empathy with precision. "
            "Avoid vague phrases like 'ASAP' or 'This is bad'; instead quantify timelines ('by Thursday at 3 PM') "
            "and frame feedback constructively around observable behaviors and outcomes."
        ),
        "tamil_explanation": (
            "உயர்மட்டத் தொழில்முறைத் தொடர்பில் தெளிவான கால அளவுகள், உணர்ச்சிவசப்படாத நடுநிலையான சொற்கள், "
            "மற்றும் ஆக்கப்பூர்வமான பின்னூட்டங்கள் (Constructive Feedback) அவசியம்."
        ),
        "examples": [
            {"english": "During yesterday's client demo, skipping the Q&A buffer left two stakeholder questions unanswered. Next time, let's reserve 10 minutes at the end.", "tamil": "நேற்றைய விளக்கக்காட்சியில் கேள்வி-பதில் நேரத்தைக் குறைத்ததால் இரண்டு கேள்விகளுக்குப் பதிலளிக்க முடியாமல் போனது. அடுத்த முறை இறுதியில் 10 நிமிடங்கள் ஒதுக்குவோம்.", "note": "SBI feedback model: constructive and solution-oriented"},
        ],
        "practice_activities": [
            {
                "prompt": "Which statement reflects constructive professional feedback?",
                "options": ["Your report is terrible.", "You never pay attention.", "Adding an executive summary at the top would help stakeholders grasp key metrics faster.", "Fix this mess immediately."],
                "answer": "Adding an executive summary at the top would help stakeholders grasp key metrics faster.",
                "explanation": "Constructive feedback focuses on actionable improvements and positive impact.",
            }
        ],
        "xp_reward": 80,
    },
    {
        "level": "Advanced",
        "module_order": 2,
        "title": "Public Speaking",
        "objectives": [
            "Hook an audience within the first 20 seconds.",
            "Use vocal variety, strategic pauses, and signposting.",
            "Manage stage nervousness and answer unexpected audience questions.",
        ],
        "explanation": (
            "Impactful public speakers organize talks around a clear core message. "
            "Use a hook (a surprising statistic, question, or brief story), signpost transitions ('My second point is...'), "
            "pause for 2 seconds after key statements so ideas land, and close with a memorable call to action."
        ),
        "tamil_explanation": (
            "மேடைப் பேச்சில் முதல் 20 வினாடிகளில் பார்வையாளர்களின் கவனத்தை ஈர்க்க ஒரு கேள்வி அல்லது சிறு கதையுடன் தொடங்குங்கள். "
            "முக்கிய கருத்துகளுக்குப் பிறகு 2 வினாடி இடைவெளி (Pause) விடுவதும், குரல் ஏற்ற இறக்கமும் பேச்சை வலிமையாக்கும்."
        ),
        "examples": [
            {"english": "Imagine standing in front of fifty decision-makers and forgetting your very first line. Three years ago, that happened to me—and it taught me the power of preparation.", "tamil": "ஐம்பது பேர் முன்னால் நின்று முதல் வரியையே மறந்துவிடுவதை கற்பனை செய்து பாருங்கள்...", "note": "Compelling narrative hook"},
        ],
        "practice_activities": [
            {
                "prompt": "Why do skilled speakers pause briefly after an important point?",
                "options": ["Because they forgot their script", "To let the audience absorb the message", "To end the speech early", "To avoid eye contact"],
                "answer": "To let the audience absorb the message",
                "explanation": "Strategic pauses create emphasis and give listeners time to process key ideas.",
            }
        ],
        "xp_reward": 85,
    },
    {
        "level": "Advanced",
        "module_order": 3,
        "title": "Presentation Skills",
        "objectives": [
            "Structure slides and verbal narration using Problem -> Solution -> Impact.",
            "Explain charts and metrics clearly without reading slides word-for-word.",
            "Handle technical glitches and tough Q&A gracefully.",
        ],
        "explanation": (
            "Your slides should support your voice, not replace it. Follow the 'headline + insight' rule: "
            "state what a chart proves ('Customer onboarding time dropped by 35%') before explaining the underlying data. "
            "Use bridging phrases for Q&A: 'That's an insightful question—let's look at the numbers.'"
        ),
        "tamil_explanation": (
            "விளக்கக்காட்சியில் (Presentation) ஸ்லைடுகளில் உள்ளதை அப்படியே வாசிக்காமல், அதன் முக்கியக் கருத்தைச் சுருக்கமாக விளக்க வேண்டும். "
            "Problem -> Solution -> Impact என்ற வரிசையில் பேசுவது பார்வையாளர்களுக்கு எளிதில் புரியும்."
        ),
        "examples": [
            {"english": "As this trend line shows, weekly active learners grew by 42% after introducing daily speaking prompts.", "tamil": "இந்த வரைபடம் காட்டுவது போல, தினசரி பேச்சுப் பயிற்சிகளை அறிமுகப்படுத்திய பிறகு வாராந்திர கற்பவர்கள் 42% அதிகரித்தனர்.", "note": "Narrating data with clear cause-and-effect"},
        ],
        "practice_activities": [
            {
                "prompt": "What is the best approach when presenting a data slide?",
                "options": ["Read every number on the table aloud", "State the key takeaway first, then highlight supporting metrics", "Turn your back to the audience", "Put 200 words on each slide"],
                "answer": "State the key takeaway first, then highlight supporting metrics",
                "explanation": "Leading with the insight helps audiences immediately understand why the data matters.",
            }
        ],
        "xp_reward": 85,
    },
    {
        "level": "Advanced",
        "module_order": 4,
        "title": "Group Discussion",
        "objectives": [
            "Initiate, contribute, and summarize effectively in a Group Discussion (GD).",
            "Interject politely without interrupting aggressively.",
            "Synthesize multiple viewpoints into a balanced conclusion.",
        ],
        "explanation": (
            "In campus placements and leadership assessments, GDs evaluate teamwork, listening, and structured thinking—not who shouts loudest. "
            "Use frameworks like PESTLE or Pros-vs-Cons to bring fresh angles, invite quieter members ('I'd love to hear Karthik's view on this'), and offer a concise summary."
        ),
        "tamil_explanation": (
            "குழு விவாதத்தில் (Group Discussion) சத்தமாகப் பேசுவதை விட, தெளிவான கருத்துகள், மற்றவர்களின் கருத்தை மதித்தல், "
            "மற்றும் விவாதத்தைச் சுருக்கமாகத் தொகுத்து வழங்குவது (Summarizing) அதிக மதிப்பெண்களைப் பெற்றுத் தரும்."
        ),
        "examples": [
            {"english": "Building on Meena's point about remote work productivity, we should also consider the mentorship challenges faced by fresh graduates.", "tamil": "மீனாவின் கருத்தைத் தொடர்ந்து, புதிய பட்டதாரிகள் எதிர்கொள்ளும் வழிகாட்டுதல் சவால்களையும் நாம் கவனிக்க வேண்டும்.", "note": "Acknowledge + Add new angle"},
        ],
        "practice_activities": [
            {
                "prompt": "Which action demonstrates strong leadership in a Group Discussion?",
                "options": ["Interrupting everyone repeatedly", "Summarizing key points and inviting quieter participants to speak", "Staying silent throughout", "Arguing emotionally"],
                "answer": "Summarizing key points and inviting quieter participants to speak",
                "explanation": "Inclusive facilitation and structured synthesis show maturity and leadership.",
            }
        ],
        "xp_reward": 85,
    },
    {
        "level": "Advanced",
        "module_order": 5,
        "title": "Interview Communication",
        "objectives": [
            "Answer behavioral questions using the STAR method (Situation, Task, Action, Result).",
            "Articulate strengths, weaknesses, and career goals authentically.",
            "Ask thoughtful closing questions to interviewers.",
        ],
        "explanation": (
            "Behavioral interview questions ('Tell me about a time you solved a tough problem') are best answered with STAR: "
            "Situation (brief context), Task (your responsibility), Action (exact steps YOU took), Result (measurable outcome). "
            "Keep answers under 2 minutes and focus on quantifiable impact."
        ),
        "tamil_explanation": (
            "நேர்காணலில் அனுபவக் கேள்விகளுக்கு STAR முறையில் பதிலளியுங்கள்: "
            "Situation (சூழல்), Task (உங்கள் பொறுப்பு), Action (நீங்கள் எடுத்த நடவடிக்கை), Result (கிடைத்த முடிவு)."
        ),
        "examples": [
            {"english": "When our lab server crashed two days before submission (S), I had to restore the app and database (T). I automated backups and rebuilt the pipeline in 6 hours (A), resulting in an on-time demo with zero data loss (R).", "tamil": "சமர்ப்பிப்பதற்கு இரண்டு நாட்களுக்கு முன் சர்வர் செயலிழந்தபோது...", "note": "Crisp STAR response"},
        ],
        "practice_activities": [
            {
                "prompt": "In the STAR interview framework, what does 'R' stand for?",
                "options": ["Reason", "Result", "Requirement", "Review"],
                "answer": "Result",
                "explanation": "STAR stands for Situation, Task, Action, Result.",
            }
        ],
        "xp_reward": 90,
    },
    {
        "level": "Advanced",
        "module_order": 6,
        "title": "Business English",
        "objectives": [
            "Use standard business idioms and negotiation vocabulary appropriately.",
            "Propose compromises and clarify deliverables in client calls.",
            "Write concise meeting agendas and follow-up recaps.",
        ],
        "explanation": (
            "Business English emphasizes alignment, accountability, and diplomacy. "
            "Key phrases include 'align on priorities', 'circle back', 'mitigate risks', 'deliverables', and 'timeline'. "
            "When negotiating, frame trade-offs clearly: 'If we include feature X in Phase 1, the delivery date shifts by one week.'"
        ),
        "tamil_explanation": (
            "வணிக ஆங்கிலத்தில் (Business English) ஒப்பந்தங்கள், காலக்கெடு, முன்னுரிமைகள் மற்றும் வாடிக்கையாளர் பேச்சுவார்த்தைகள் "
            "தெளிவாகவும் இணக்கமாகவும் இருக்க வேண்டும்."
        ),
        "examples": [
            {"english": "To stay on schedule for Friday's launch, let's prioritize the core checkout flow and move analytics enhancements to Phase 2.", "tamil": "வெள்ளிக்கிழமை வெளியீட்டை சரியான நேரத்தில் முடிக்க, முதன்மைப் பணிகளுக்கு முன்னுரிமை அளிப்போம்.", "note": "Diplomatic scope prioritization"},
        ],
        "practice_activities": [
            {
                "prompt": "What does 'deliverables' mean in a business project?",
                "options": ["Office lunch orders", "Tangible outputs or results promised by a deadline", "Travel tickets", "Personal hobbies"],
                "answer": "Tangible outputs or results promised by a deadline",
                "explanation": "Deliverables are the specific items, reports, or products a team commits to producing.",
            }
        ],
        "xp_reward": 85,
    },
    {
        "level": "Advanced",
        "module_order": 7,
        "title": "Advanced Vocabulary",
        "objectives": [
            "Use nuanced academic and corporate vocabulary naturally.",
            "Understand subtle differences between near-synonyms (e.g., 'ambiguous' vs 'vague').",
            "Avoid wordiness by choosing concise, high-impact verbs.",
        ],
        "explanation": (
            "Advanced speakers replace bloated phrases with crisp vocabulary: "
            "'ubiquitous' (everywhere), 'pragmatic' (practical), 'mitigate' (reduce severity), 'articulate' (express clearly), 'consensus' (general agreement). "
            "Always match vocabulary to your audience—clarity beats showing off rare words."
        ),
        "tamil_explanation": (
            "உயர்நிலைச் சொற்கள் கருத்தை மிகத் துல்லியமாகவும் சுருக்கமாகவும் வெளிப்படுத்த உதவுகின்றன: "
            "Pragmatic (நடைமுறை சார்ந்த), Mitigate (தீவிரத்தைக் குறைத்தல்), Consensus (பொதுவான உடன்பாடு)."
        ),
        "examples": [
            {"english": "We reached a consensus after evaluating pragmatic solutions to mitigate the delay.", "tamil": "தாமதத்தைக் குறைப்பதற்கான நடைமுறைத் தீர்வுகளை மதிப்பிட்ட பிறகு நாங்கள் ஒருமித்த கருத்துக்கு வந்தோம்.", "note": "Natural advanced business sentence"},
        ],
        "practice_activities": [
            {
                "prompt": "Which word means 'practical and realistic rather than purely theoretical'?",
                "options": ["Pragmatic", "Ambiguous", "Ephemeral", "Redundant"],
                "answer": "Pragmatic",
                "explanation": "'Pragmatic' describes a sensible, practical approach to solving problems.",
            }
        ],
        "xp_reward": 85,
    },
    {
        "level": "Advanced",
        "module_order": 8,
        "title": "Professional Writing",
        "objectives": [
            "Draft persuasive executive summaries, proposals, and formal letters.",
            "Eliminate passive clutter, redundancies, and run-on sentences.",
            "Proofread for tone, structure, and grammatical precision.",
        ],
        "explanation": (
            "Great professional writing respects the reader's time. Use the BLUF principle (Bottom Line Up Front): "
            "put the recommendation or key conclusion in the opening paragraph, use active voice where accountability matters, "
            "and trim filler phrases ('due to the fact that' -> 'because')."
        ),
        "tamil_explanation": (
            "சிறந்த தொழில்முறை எழுத்தில் BLUF (Bottom Line Up Front) முறை மிகவும் பயனுள்ளது: "
            "முக்கியப் பரிந்துரையைத் தொடக்கத்திலேயே சொல்லி, தேவையற்ற நீண்ட சொற்றொடர்களைத் தவிர்த்துச் சுருக்கமாக எழுத வேண்டும்."
        ),
        "examples": [
            {"english": "Wordy: 'Due to the fact that the server was down, we could not test.' -> Concise: 'Because the server was down, testing was delayed.'", "tamil": "தேவையற்ற சொற்களை நீக்கி சுருக்கமாகவும் தெளிவாகவும் எழுதும் முறை.", "note": "Concise editing"},
        ],
        "practice_activities": [
            {
                "prompt": "Which edit makes 'In order to improve our team velocity, we should automate testing' more concise?",
                "options": ["For the purpose of improving team velocity...", "To improve team velocity, we should automate testing.", "Because of improving team velocity...", "Team velocity improving requires..."],
                "answer": "To improve team velocity, we should automate testing.",
                "explanation": "Replacing 'In order to' with 'To' removes unnecessary filler without losing meaning.",
            }
        ],
        "xp_reward": 90,
    },
]

LISTENING_SEED = [
    {
        "level": "Beginner",
        "category": "Daily Conversation",
        "title": "At the Coffee Shop",
        "transcript": (
            "Customer: Good morning! Could I have a medium filter coffee and two vegetable puffs, please? "
            "Cashier: Certainly! Would you like your coffee with less sugar or regular sugar? "
            "Customer: Less sugar, please. How much is the total? "
            "Cashier: That will be one hundred and twenty rupees. Your order will be ready in three minutes."
        ),
        "tamil_summary": "ஒரு வாடிக்கையாளர் காபி கடையில் சர்க்கரை குறைவாக ஒரு பில்டர் காபியும் இரண்டு பஃப்ஸும் ஆர்டர் செய்கிறார். மொத்தத் தொகை 120 ரூபாய்; 3 நிமிடங்களில் தயாராகும்.",
        "questions": [
            {
                "question": "What did the customer order?",
                "options": ["Tea and samosa", "Medium filter coffee and two vegetable puffs", "Cold coffee and cake", "Water and sandwich"],
                "answer": "Medium filter coffee and two vegetable puffs",
                "explanation": "The customer asked for a medium filter coffee and two vegetable puffs.",
            },
            {
                "question": "How did the customer want the coffee?",
                "options": ["With extra sugar", "Without milk", "With less sugar", "Iced"],
                "answer": "With less sugar",
                "explanation": "The customer replied: 'Less sugar, please.'",
            },
            {
                "question": "How long will the order take?",
                "options": ["One minute", "Three minutes", "Ten minutes", "Fifteen minutes"],
                "answer": "Three minutes",
                "explanation": "The cashier stated: 'Your order will be ready in three minutes.'",
            },
        ],
        "xp_reward": 40,
    },
    {
        "level": "Beginner",
        "category": "Audio Lesson",
        "title": "My Morning Routine",
        "transcript": (
            "Hello, my name is Divya. Every weekday, I wake up at six o'clock in the morning. "
            "After brushing my teeth, I go for a twenty-minute walk in the park near my house. "
            "At seven thirty, I eat breakfast with my family and then take the eight fifteen bus to college. "
            "Following a simple morning routine helps me stay calm and energetic all day."
        ),
        "tamil_summary": "திவ்யா தினமும் காலை 6 மணிக்கு எழுந்து, பூங்காவில் 20 நிமிடம் நடந்து, 7:30-க்கு குடும்பத்துடன் காலை உணவு சாப்பிட்டு 8:15 பேருந்தில் கல்லூரிக்குச் செல்கிறார்.",
        "questions": [
            {
                "question": "What time does Divya wake up on weekdays?",
                "options": ["5:30 AM", "6:00 AM", "7:00 AM", "7:30 AM"],
                "answer": "6:00 AM",
                "explanation": "Divya says she wakes up at six o'clock every weekday.",
            },
            {
                "question": "How does she travel to college?",
                "options": ["By train", "By bicycle", "By bus", "By car"],
                "answer": "By bus",
                "explanation": "She takes the 8:15 bus to college.",
            },
        ],
        "xp_reward": 40,
    },
    {
        "level": "Intermediate",
        "category": "Daily Conversation",
        "title": "Scheduling a Team Meeting",
        "transcript": (
            "Arjun: Hi Sneha, do you have a moment to coordinate tomorrow's design review? "
            "Sneha: Sure, Arjun. Morning works best for me because I have client calls after two PM. "
            "Arjun: Let's book the conference room from ten thirty to eleven fifteen AM. I'll share the agenda and slides tonight. "
            "Sneha: Perfect. Please invite Vikram as well so he can review the mobile layout."
        ),
        "tamil_summary": "அர்ஜுனும் சினேகாவும் நாளை காலை 10:30 முதல் 11:15 வரை வடிவமைப்பு மறுஆய்வுக் கூட்டத்தைத் திட்டமிடுகின்றனர்; விக்ரமையும் அழைக்க முடிவு செய்கின்றனர்.",
        "questions": [
            {
                "question": "Why does Sneha prefer a morning meeting?",
                "options": ["She leaves early", "She has client calls after 2 PM", "The room is closed in the afternoon", "She has lunch at 11 AM"],
                "answer": "She has client calls after 2 PM",
                "explanation": "Sneha says she has client calls after two PM.",
            },
            {
                "question": "What time is the meeting scheduled?",
                "options": ["9:00 to 9:45 AM", "10:30 to 11:15 AM", "2:00 to 3:00 PM", "4:00 to 4:30 PM"],
                "answer": "10:30 to 11:15 AM",
                "explanation": "Arjun suggests 10:30 to 11:15 AM.",
            },
        ],
        "xp_reward": 50,
    },
    {
        "level": "Advanced",
        "category": "Audio Lesson",
        "title": "Handling Challenging Client Feedback",
        "transcript": (
            "In high-stakes client engagements, defensive reactions escalate tension quickly. "
            "When a stakeholder raises concerns about missed timelines or unexpected bugs, start by acknowledging the impact on their business. "
            "Next, separate facts from assumptions, present a concrete remediation plan with realistic milestones, "
            "and confirm written alignment before ending the call. Transparency rebuilds trust faster than excuses."
        ),
        "tamil_summary": "வாடிக்கையாளர் அதிருப்தி தெரிவிக்கும்போது தற்காப்பு மனநிலையைத் தவிர்த்து, முதலில் அதன் தாக்கத்தைப் புரிந்துகொண்டு, தெளிவான தீர்வுத் திட்டத்தையும் கால அட்டவணையையும் வழங்குவதே நம்பிக்கையை மீண்டும் கட்டியெழுப்பும்.",
        "questions": [
            {
                "question": "What should you do FIRST when a stakeholder raises a concern?",
                "options": ["Blame the testing team", "Acknowledge the impact on their business", "End the call", "Promise instant fixes without checking"],
                "answer": "Acknowledge the impact on their business",
                "explanation": "The passage emphasizes starting by acknowledging the business impact.",
            },
            {
                "question": "According to the lesson, what rebuilds trust faster than excuses?",
                "options": ["Silence", "Transparency", "Long emails", "Changing topics"],
                "answer": "Transparency",
                "explanation": "The final sentence states: 'Transparency rebuilds trust faster than excuses.'",
            },
        ],
        "xp_reward": 60,
    },
]

QUESTIONS_SEED = [
    # Grammar Test
    {"category": "Grammar Test", "level": "Beginner", "question_type": "mcq", "question_text": "Choose the correct sentence:", "passage": "", "options": ["She go to school daily.", "She goes to school daily.", "She going to school daily.", "She is go to school daily."], "correct_answer": "She goes to school daily.", "explanation": "Third-person singular 'She' takes 'goes' in the simple present.", "marks": 1},
    {"category": "Grammar Test", "level": "Beginner", "question_type": "fill_blank", "question_text": "Fill in the blank with an article (a / an / the): He ate ___ orange after lunch.", "passage": "", "options": [], "correct_answer": "an", "explanation": "'Orange' starts with a vowel sound, so use 'an'.", "marks": 1},
    {"category": "Grammar Test", "level": "Intermediate", "question_type": "sentence_correction", "question_text": "Correct the sentence: 'They has finished their homework yesterday.'", "passage": "", "options": [], "correct_answer": "They finished their homework yesterday.", "explanation": "With a specific past time marker ('yesterday'), use Simple Past ('finished'), not Present Perfect.", "marks": 2},
    {"category": "Grammar Test", "level": "Intermediate", "question_type": "mcq", "question_text": "Neither the teacher nor the students ___ in the hall.", "passage": "", "options": ["was", "were", "is", "has"], "correct_answer": "were", "explanation": "With 'neither...nor', the verb agrees with the closer subject ('students' -> plural 'were').", "marks": 1},
    {"category": "Grammar Test", "level": "Advanced", "question_type": "mcq", "question_text": "Had she known about the traffic, she ___ earlier.", "passage": "", "options": ["would leave", "will leave", "would have left", "left"], "correct_answer": "would have left", "explanation": "Third conditional uses 'had + V3' with 'would have + V3'.", "marks": 2},
    # Vocabulary Test
    {"category": "Vocabulary Test", "level": "Beginner", "question_type": "mcq", "question_text": "Choose the synonym of 'Happy':", "passage": "", "options": ["Sad", "Joyful", "Angry", "Tired"], "correct_answer": "Joyful", "explanation": "'Joyful' means feeling great happiness.", "marks": 1},
    {"category": "Vocabulary Test", "level": "Intermediate", "question_type": "mcq", "question_text": "What does 'Concise' mean?", "passage": "", "options": ["Very long and confusing", "Brief and clearly expressed", "Loud and aggressive", "Outdated"], "correct_answer": "Brief and clearly expressed", "explanation": "Concise writing gives a lot of information clearly in few words.", "marks": 1},
    {"category": "Vocabulary Test", "level": "Intermediate", "question_type": "fill_blank", "question_text": "Fill in the missing verb in the collocation: 'Please ___ attention during the briefing.'", "passage": "", "options": [], "correct_answer": "pay", "explanation": "The standard English collocation is 'pay attention'.", "marks": 1},
    {"category": "Vocabulary Test", "level": "Advanced", "question_type": "mcq", "question_text": "Choose the best meaning of 'Mitigate':", "passage": "", "options": ["Make less severe or painful", "Increase rapidly", "Ignore completely", "Delay indefinitely"], "correct_answer": "Make less severe or painful", "explanation": "To mitigate a risk means to reduce its severity or impact.", "marks": 2},
    # Listening Test
    {"category": "Listening Test", "level": "Beginner", "question_type": "mcq", "question_text": "Listen carefully to the prompt: 'Good morning, platform two! The express train to Bengaluru will depart in ten minutes.' Where is the train going?", "passage": "Good morning, platform two! The express train to Bengaluru will depart in ten minutes.", "options": ["Chennai", "Bengaluru", "Coimbatore", "Madurai"], "correct_answer": "Bengaluru", "explanation": "The announcement specifies the express train to Bengaluru.", "marks": 1},
    {"category": "Listening Test", "level": "Intermediate", "question_type": "mcq", "question_text": "Audio announcement: 'Due to heavy rain, the outdoor sports meet has been moved to the indoor auditorium at 3 PM.' What changed?", "passage": "Due to heavy rain, the outdoor sports meet has been moved to the indoor auditorium at 3 PM.", "options": ["It was cancelled", "It moved to the indoor auditorium", "It starts at 9 AM", "It is only for teachers"], "correct_answer": "It moved to the indoor auditorium", "explanation": "The venue shifted from outdoors to the indoor auditorium.", "marks": 1},
    {"category": "Listening Test", "level": "Advanced", "question_type": "fill_blank", "question_text": "Listen and fill in the blank: 'Our quarterly customer satisfaction score reached ___ percent.' (Transcript: ninety-four)", "passage": "Our quarterly customer satisfaction score reached ninety-four percent, up from eighty-eight percent last quarter.", "options": [], "correct_answer": "94", "explanation": "Ninety-four percent equals 94.", "marks": 2},
    # Reading Test
    {"category": "Reading Test", "level": "Intermediate", "question_type": "mcq", "question_text": "According to the passage, why is active listening important in teamwork?", "passage": "Active listening is more than hearing words; it means focusing completely on the speaker, noticing key concerns, and confirming understanding before responding. Teams that practice active listening reduce misunderstandings and solve problems faster.", "options": ["It lets you interrupt quickly", "It reduces misunderstandings and speeds up problem solving", "It replaces written documentation", "It avoids meetings altogether"], "correct_answer": "It reduces misunderstandings and speeds up problem solving", "explanation": "The passage directly notes that active listening reduces misunderstandings and solves problems faster.", "marks": 2},
    {"category": "Reading Test", "level": "Intermediate", "question_type": "mcq", "question_text": "What is the first part of active listening mentioned in the passage?",
    "passage": "Active listening is more than hearing words; it means focusing completely on the speaker, noticing key concerns, and confirming understanding before responding. Teams that practice active listening reduce misunderstandings and solve problems faster.", "options": ["Speaking louder", "Focusing completely on the speaker", "Taking photos", "Changing the topic"], "correct_answer": "Focusing completely on the speaker", "explanation": "The passage defines active listening as focusing completely on the speaker.", "marks": 1},
    {"category": "Reading Test", "level": "Advanced", "question_type": "fill_blank", "question_text": "From the passage, complete the phrase: 'Active listening reduces ___.'", "passage": "Active listening is more than hearing words; it means focusing completely on the speaker, noticing key concerns, and confirming understanding before responding. Teams that practice active listening reduce misunderstandings and solve problems faster.", "options": [], "correct_answer": "misunderstandings", "explanation": "The passage explicitly says 'reduce misunderstandings'.", "marks": 2},
    # Sentence Formation Test
    {"category": "Sentence Formation Test", "level": "Beginner", "question_type": "mcq", "question_text": "Arrange into a proper sentence: (every / books / reads / she / evening)", "passage": "", "options": ["Every evening reads she books.", "She reads books every evening.", "Books she reads evening every.", "She every evening books reads."], "correct_answer": "She reads books every evening.", "explanation": "Subject (She) + Verb (reads) + Object (books) + Time (every evening).", "marks": 1},
    {"category": "Sentence Formation Test", "level": "Intermediate", "question_type": "sentence_correction", "question_text": "Rewrite correctly: 'I am agree with your suggestion.'", "passage": "", "options": [], "correct_answer": "I agree with your suggestion.", "explanation": "'Agree' is a main verb, so do not use 'am' before it.", "marks": 2},
    {"category": "Sentence Formation Test", "level": "Intermediate", "question_type": "sentence_correction", "question_text": "Rewrite correctly: 'Please revert back to me soon.'", "passage": "", "options": [], "correct_answer": "Please reply to me soon.", "explanation": "'Revert back' is redundant; use 'reply to me' or 'get back to me'.", "marks": 2},
    # Speaking Assessment (structured prompts + self/written/voice evaluation)
    {"category": "Speaking Assessment", "level": "Beginner", "question_type": "mcq", "question_text": "Which response is best when asked 'Tell me about your hometown'?", "passage": "", "options": ["Madurai.", "I am from Madurai, a historic city famous for its temples and vibrant culture.", "Yes, hometown.", "No speak."], "correct_answer": "I am from Madurai, a historic city famous for its temples and vibrant culture.", "explanation": "A complete, descriptive sentence makes your spoken English natural and engaging.", "marks": 1},
    {"category": "Speaking Assessment", "level": "Intermediate", "question_type": "mcq", "question_text": "How should you handle forgetting a word mid-sentence while speaking?", "passage": "", "options": ["Stop speaking permanently", "Use a simpler synonym or describe it briefly and keep going", "Switch languages immediately", "Apologize five times"], "correct_answer": "Use a simpler synonym or describe it briefly and keep going", "explanation": "Paraphrasing keeps fluency smooth even when you forget an exact word.", "marks": 1},
    {"category": "Speaking Assessment", "level": "Advanced", "question_type": "sentence_correction", "question_text": "Improve this spoken interview line into professional English: 'I didn't do nothing wrong in that project.'", "passage": "", "options": [], "correct_answer": "I did not do anything wrong in that project.", "explanation": "Avoid double negatives ('didn't' + 'nothing'). Use 'did not do anything'.", "marks": 2},
    # Weekly Test
    {"category": "Weekly Test", "level": "Beginner", "question_type": "mcq", "question_text": "Choose the correct past tense of 'Teach':", "passage": "", "options": ["teached", "taught", "teach", "teaching"], "correct_answer": "taught", "explanation": "'Teach' is an irregular verb; its past tense is 'taught'.", "marks": 1},
    {"category": "Weekly Test", "level": "Intermediate", "question_type": "mcq", "question_text": "Identify the correctly punctuated formal sentence:", "passage": "", "options": ["However we decided to proceed.", "However, we decided to proceed.", "However; we decided to proceed.", "However: we decided to proceed."], "correct_answer": "However, we decided to proceed.", "explanation": "Introductory transition words like 'However' take a comma after them.", "marks": 1},
    {"category": "Weekly Test", "level": "Intermediate", "question_type": "fill_blank", "question_text": "Fill in the preposition: 'She is good ___ public speaking.'", "passage": "", "options": [], "correct_answer": "at", "explanation": "The standard preposition after 'good' for skills is 'at' (good at).", "marks": 1},
    {"category": "Weekly Test", "level": "Advanced", "question_type": "sentence_correction", "question_text": "Correct the sentence: 'Despite of the rain, the event started on time.'", "passage": "", "options": [], "correct_answer": "Despite the rain, the event started on time.", "explanation": "'Despite' is never followed by 'of' (unlike 'In spite of').", "marks": 2},
    # Final Level Examination
    {"category": "Final Level Examination", "level": "Beginner", "question_type": "mcq", "question_text": "Choose the correct sentence:", "passage": "", "options": ["He don't like coffee.", "He doesn't likes coffee.", "He doesn't like coffee.", "He not like coffee."], "correct_answer": "He doesn't like coffee.", "explanation": "Use 'doesn't' + base verb 'like' for third-person singular.", "marks": 2},
    {"category": "Final Level Examination", "level": "Beginner", "question_type": "fill_blank", "question_text": "Complete: 'We ___ watching a movie right now.' (is / am / are)", "passage": "", "options": [], "correct_answer": "are", "explanation": "Plural subject 'We' takes 'are'.", "marks": 1},
    {"category": "Final Level Examination", "level": "Intermediate", "question_type": "mcq", "question_text": "Convert to Passive: 'The team launched the product yesterday.'", "passage": "", "options": ["The product was launched by the team yesterday.", "The product is launched by the team yesterday.", "The product launched the team yesterday.", "The product has launched yesterday."], "correct_answer": "The product was launched by the team yesterday.", "explanation": "Past simple active becomes 'was/were + V3'.", "marks": 2},
    {"category": "Final Level Examination", "level": "Advanced", "question_type": "mcq", "question_text": "Which opening best follows the STAR method for an interview?",
    "passage": "", "options": ["I'm a hard worker and perfectionist.", "In my final-year capstone, our API latency spiked to 4 seconds, so I led the caching redesign that cut response time by 70%.", "I want a high salary.", "I prefer not to work in teams."], "correct_answer": "In my final-year capstone, our API latency spiked to 4 seconds, so I led the caching redesign that cut response time by 70%.", "explanation": "It concisely establishes Situation, Task, Action, and measurable Result.", "marks": 2},
    {"category": "Final Level Examination", "level": "Advanced", "question_type": "sentence_correction", "question_text": "Correct the sentence: 'Looking forward to hear from you.'", "passage": "", "options": [], "correct_answer": "Looking forward to hearing from you.", "explanation": "'Look forward to' is followed by a gerund (-ing form): 'hearing'.", "marks": 2},
]

VIDEO_LESSONS_SEED = [
    {
        "level": "Beginner",
        "category": "English Learning Video Lessons",
        "title": "Mastering English Greetings & Self-Introduction",
        "description": "Learn natural ways to greet people and introduce yourself clearly in everyday situations.",
        "video_source": "https://www.youtube.com/watch?v=sp3xU5b1C0I",
        "transcript": (
            "Hello everyone! When you meet someone for the first time, start with a warm greeting like 'Hello' or 'Good morning'. "
            "Share your name using 'I am' or 'My name is', mention where you are from, and add one friendly detail such as what you study or enjoy. "
            "Remember to smile and maintain comfortable eye contact."
        ),
        "questions": [
            {
                "question": "Which phrase is best for stating your name?",
                "options": ["Myself Arjun", "I am Arjun", "Me name Arjun", "Arjun myself"],
                "answer": "I am Arjun",
                "explanation": "Use 'I am...' or 'My name is...' for natural introductions.",
            },
            {
                "question": "What helps make a first introduction welcoming?",
                "options": ["Speaking very fast", "A warm greeting and eye contact", "Looking at your shoes", "Giving one-word answers"],
                "answer": "A warm greeting and eye contact",
                "explanation": "Warmth and eye contact build immediate rapport.",
            },
        ],
    },
    {
        "level": "Beginner",
        "category": "Daily Conversation Videos",
        "title": "Ordering Food & Asking Politely at a Restaurant",
        "description": "Essential phrases for booking tables, ordering meals, and asking for the check politely.",
        "video_source": "https://www.youtube.com/watch?v=bgfdqVmVjfk",
        "transcript": (
            "In a restaurant, polite requests make interactions pleasant. Use 'Could I see the menu, please?' or 'I'd like to order the grilled vegetable wrap.' "
            "If you have dietary preferences, say 'Could you make it less spicy?' When finished, ask 'Excuse me, could we have the bill, please?'"
        ),
        "questions": [
            {
                "question": "Which phrase is a polite way to order?",
                "options": ["Give me food.", "I'd like to order the vegetable wrap, please.", "Bring menu now.", "Food fast!"],
                "answer": "I'd like to order the vegetable wrap, please.",
                "explanation": "'I'd like to...' is polite and natural.",
            }
        ],
    },
    {
        "level": "Intermediate",
        "category": "Interview Communication Videos",
        "title": "How to Answer 'Tell Me About Yourself' in Interviews",
        "description": "Use the Present-Past-Future framework to deliver a crisp 60-second interview opener.",
        "video_source": "https://www.youtube.com/watch?v=kayOhGRcNt4",
        "transcript": (
            "When an interviewer asks 'Tell me about yourself', do not recite your entire life story. "
            "Use Present-Past-Future: start with your current role or studies, highlight one or two past achievements with results, "
            "and connect why you are excited about this future opportunity."
        ),
        "questions": [
            {
                "question": "What does the Present-Past-Future interview formula start with?",
                "options": ["Childhood hobbies", "Your current role or studies", "Salary demands", "Family tree"],
                "answer": "Your current role or studies",
                "explanation": "Start with where you are right now professionally or academically.",
            }
        ],
    },
    {
        "level": "Advanced",
        "category": "Presentation Practice Videos",
        "title": "Structuring High-Impact Business Presentations",
        "description": "Learn how to open strong, structure three key pillars, and handle Q&A confidently.",
        "video_source": "https://www.youtube.com/watch?v=MnIPpUIHYSc",
        "transcript": (
            "Great presentations follow a simple rhythm: Hook your audience, state your core thesis, walk through three clear supporting points with real examples, "
            "and end with a concrete next step. Speak slightly slower than normal conversation so listeners absorb every insight."
        ),
        "questions": [
            {
                "question": "Why should you speak slightly slower during a presentation?",
                "options": ["To make the talk boring", "So listeners can absorb every insight clearly", "To fill time", "Because microphones fail"],
                "answer": "So listeners can absorb every insight clearly",
                "explanation": "Measured pacing improves comprehension and executive presence.",
            }
        ],
    },
    {
        "level": "Advanced",
        "category": "Professional Communication Videos",
        "title": "Leading Productive Workplace Meetings",
        "description": "Master agenda setting, inclusive facilitation, and summarizing action items.",
        "video_source": "https://www.youtube.com/watch?v=5211h8Y5bO4",
        "transcript": (
            "Every effective meeting begins with a clear objective. Keep discussions focused by parking off-topic items for later, "
            "inviting quieter teammates to share input, and closing with explicit action owners and deadlines."
        ),
        "questions": [
            {
                "question": "How should an effective meeting close?",
                "options": ["Without any summary", "With explicit action owners and deadlines", "By starting a new unrelated topic", "Suddenly leaving the call"],
                "answer": "With explicit action owners and deadlines",
                "explanation": "Clear owners and deadlines ensure accountability after the meeting.",
            }
        ],
    },
]

WORD_OF_THE_DAY_LIST = [
    {"word": "Articulate", "pos": "Adjective / Verb", "phonetic": "/ɑːrˈtɪk.jə.lət/", "meaning": "Able to express thoughts and ideas clearly and effectively in speech or writing.", "tamil": "தெளிவாகவும் சரளமாகவும் கருத்துகளை வெளிப்படுத்தும் திறன்", "example": "She gave an articulate summary of the project results during the review."},
    {"word": "Resilient", "pos": "Adjective", "phonetic": "/rɪˈzɪl.i.ənt/", "meaning": "Able to recover quickly from setbacks, mistakes, or difficult situations.", "tamil": "சவால்களிலிருந்து விரைவில் மீண்டு வரும் மனவலிமை", "example": "Resilient learners treat grammar mistakes as stepping stones rather than failures."},
    {"word": "Concise", "pos": "Adjective", "phonetic": "/kənˈsaɪs/", "meaning": "Giving a lot of information clearly and in a few words; brief but comprehensive.", "tamil": "சுருக்கமாகவும் தெளிவாகவும் உள்ள", "example": "Keep your daily standup updates concise so everyone stays focused."},
    {"word": "Collaborate", "pos": "Verb", "phonetic": "/kəˈlæb.ə.reɪt/", "meaning": "To work jointly with others on an activity, project, or goal.", "tamil": "மற்றவர்களுடன் இணைந்து பணியாற்றுதல்", "example": "Students collaborate in pairs to practice real-world roleplay dialogues."},
    {"word": "Persuasive", "pos": "Adjective", "phonetic": "/pərˈsweɪ.sɪv/", "meaning": "Good at convincing others to believe or do something through clear reasoning.", "tamil": "மற்றவர்களை நம்பவைக்கும் திறன் கொண்ட", "example": "His persuasive presentation convinced the panel to approve the new initiative."},
    {"word": "Empathy", "pos": "Noun", "phonetic": "/ˈem.pə.θi/", "meaning": "The ability to understand and share the feelings or perspective of another person.", "tamil": "பிறரின் உணர்வுகளைப் புரிந்துகொள்ளும் பக்குவம்", "example": "Listening with empathy makes workplace communication far more respectful."},
    {"word": "Diligent", "pos": "Adjective", "phonetic": "/ˈdɪl.ɪ.dʒənt/", "meaning": "Showing steady, careful, and persistent effort in your work or studies.", "tamil": "விடாமுயற்சியும் கவனமும் கொண்ட", "example": "Her diligent daily speaking practice helped her pass the final examination."},
]

DAILY_CHALLENGES_POOL = [
    {"prompt": "Fix the grammar error: 'He didn't went to the office yesterday.'", "options": ["He didn't go to the office yesterday.", "He didn't goes to the office yesterday.", "He not went to the office yesterday.", "He didn't going to the office yesterday."], "answer": "He didn't go to the office yesterday.", "explanation": "After 'did not / didn't', always use the base form of the verb ('go')."},
    {"prompt": "Choose the right preposition: 'The meeting has been postponed ___ Monday.'", "options": ["to", "at", "in", "by"], "answer": "to", "explanation": "Events are postponed 'to' or 'until' a new date."},
    {"prompt": "Pick the best professional phrase to ask for clarification:", "options": ["What are you saying?", "Could you please clarify what you mean by that?", "Repeat fast!", "I don't get nothing."], "answer": "Could you please clarify what you mean by that?", "explanation": "'Could you please clarify...' is polite and clear in both academic and workplace settings."},
    {"prompt": "Choose the correct word: 'Everyone in the class ___ ready for the quiz.'", "options": ["is", "are", "were", "have"], "answer": "is", "explanation": "Indefinite pronouns like 'Everyone' take a singular verb ('is')."},
    {"prompt": "Identify the correct spelling:", "options": ["Pronounciation", "Pronunciation", "Pronansiation", "Pronounciatione"], "answer": "Pronunciation", "explanation": "Notice it is 'pro-nun-ciation' (no 'o' after the second 'n')."},
]

GRAMMAR_REFERENCE = [
    {"topic": "Present Simple vs Present Continuous", "rule": "Use Present Simple for habits/facts ('I read daily'). Use Present Continuous for actions happening right now ('I am reading now').", "tamil": "வழக்கமான செயல்களுக்கு Simple Present; இப்போது நடக்கும் செயல்களுக்கு Present Continuous.", "example": "She speaks Tamil at home, but she is speaking English right now."},
    {"topic": "Prepositions of Time (At, On, In)", "rule": "AT = exact times (at 7:30 AM, at night). ON = days & dates (on Monday, on 14th December). IN = months, years, seasons, parts of day (in May, in 2026, in the morning).", "tamil": "நேரம் -> AT | நாள்/தேதி -> ON | மாதம்/ஆண்டு -> IN.", "example": "Our class starts at 9 AM on Monday in December."},
    {"topic": "Countable vs Uncountable Nouns", "rule": "Use 'many / a few' with countable nouns (books, ideas). Use 'much / a little' with uncountable nouns (water, advice, information). Note: 'information' and 'advice' never take -s!", "tamil": "எண்ணக்கூடியவற்றுக்கு many/few; எண்ண முடியாதவற்றுக்கு much/little. 'informations', 'advices' என எழுதக்கூடாது.", "example": "She gave me some useful advice (NOT advices)."},
    {"topic": "Conditionals (If Clauses)", "rule": "Type 1 (Real): If it rains, I will stay home. Type 2 (Imaginary): If I had wings, I would fly. Type 3 (Past regret): If I had studied harder, I would have passed.", "tamil": "நிபந்தனை வாக்கியங்கள்: நிகழக்கூடியது (will), கற்பனை (would), கடந்தகால வருத்தம் (would have).", "example": "If you practice daily, your fluency will improve rapidly."},
    {"topic": "Subject-Verb Agreement", "rule": "Singular subjects take singular verbs; plural subjects take plural verbs. Words like 'Each', 'Every', 'Everyone', 'Someone' are always singular.", "tamil": "Each, Everyone போன்றவை ஒருமை வினைச்சொல்லை (is/has) மட்டுமே எடுக்கும்.", "example": "Each student has a personal dashboard."},
]

BUILTIN_DICTIONARY = {
    "articulate": {"pos": "Adjective / Verb", "phonetic": "/ɑːrˈtɪk.jə.lət/", "meaning": "Expressing ideas clearly and fluently.", "tamil": "தெளிவாக வெளிப்படுத்தும்", "synonyms": ["eloquent", "clear", "coherent"], "example": "He is an articulate speaker."},
    "fluency": {"pos": "Noun", "phonetic": "/ˈfluː.ən.si/", "meaning": "The ability to speak or write a language smoothly, easily, and accurately.", "tamil": "தங்குதடையின்றிப் பேசும் சரளம்", "synonyms": ["smoothness", "ease", "proficiency"], "example": "Daily practice builds English fluency."},
    "confidence": {"pos": "Noun", "phonetic": "/ˈkɒn.fɪ.dəns/", "meaning": "A feeling of trust in your own abilities and judgment.", "tamil": "தன்னம்பிக்கை", "synonyms": ["self-assurance", "belief", "poise"], "example": "Speak slowly and with confidence."},
    "comprehension": {"pos": "Noun", "phonetic": "/ˌkɒm.prɪˈhen.ʃən/", "meaning": "The ability to understand spoken or written language.", "tamil": "புரிந்துகொள்ளும் திறன்", "synonyms": ["understanding", "grasp"], "example": "Listening exercises strengthen comprehension."},
    "etiquette": {"pos": "Noun", "phonetic": "/ˈet.ɪ.ket/", "meaning": "The customary code of polite behavior in society or among professionals.", "tamil": "நல்லொழுக்கம் / பண்பாடு", "synonyms": ["manners", "courtesy", "protocol"], "example": "Email etiquette matters in corporate communication."},
    "persevere": {"pos": "Verb", "phonetic": "/ˌpɜːr.sɪˈvɪər/", "meaning": "To continue trying to achieve something despite difficulties.", "tamil": "விடாமுயற்சியுடன் தொடர்தல்", "synonyms": ["persist", "continue", "endure"], "example": "Persevere with speaking practice even when you feel shy."},
}
