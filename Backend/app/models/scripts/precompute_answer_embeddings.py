"""
Precompute Answer Embeddings for RAG Evaluation

This script:
1. Loads the expected answers from the RAG evaluator
2. Generates embeddings for each expected answer
3. Saves them to a JSON file for fast loading during evaluation
4. Eliminates the need to compute expected answer embeddings during each evaluation

This significantly speeds up the evaluation pipeline by computing
expected answer embeddings only once.

Run: python -m app.scripts.precompute_answer_embeddings
"""

import os
import sys
import json
import asyncio
import httpx
from typing import List, Dict

# Expected answers (copied from rag_evaluator.py to avoid database dependencies)
EXPECTED_ANSWERS = {
    1: {
        "question": "What was the exact monthly salary offered to Eleanor Whitmore for the lighthouse keeper position at Cape Meridian, and on what specific date in 1892 did the storm occur that led to the wreck of the \"Maritime Grace\"?",
        "answer": "Eleanor Whitmore was offered forty-two dollars per month for the lighthouse keeper position at Cape Meridian. The storm that led to the wreck of the Maritime Grace occurred on October 17th, 1892."
    },
    2: {
        "question": "What was the initial budget authorized by Archduke Leopold for the imperial astronomical clock project in Vienna, and what bonus amount was offered for early completion?",
        "answer": "Archduke Leopold authorized a budget of twenty thousand florins for the imperial astronomical clock project, with a bonus of five thousand florins if it was completed ahead of schedule."
    },
    3: {
        "question": "What is the name of the elderly shepherd patriarch who taught Marcus Venturi about the \"celestial silk road\" in the Kunlun Mountains, and how many camels were in his caravan when it departed Samarkand on April 2nd, 1271?",
        "answer": "The elderly shepherd patriarch was named Toghan. The caravan had forty-three camels when it departed Samarkand on April 2nd, 1271."
    },
    4: {
        "question": "What was the name of the small church in Florence where a Medici daughter revealed her true self to the painter Alessandro Monteverdi, and what deadline was given for the portrait's completion?",
        "answer": "The church was Santa Maria Maddalena dei Pazzi in Florence. The deadline given for the portrait's completion was December 15th."
    },
    5: {
        "question": "What notation did historians discover in 1998 on the margins of Mateo Cardoso's 1505 chart of the African coast, and what did it confirm about the map's true creator?",
        "answer": "Historians discovered the notation \"IC fecit\" (Isabella Cardoso made this) on the margins of the 1505 chart, confirming that Isabella Cardoso, not her brother Mateo, was the true creator of the map."
    },
    6: {
        "question": "What was the name of the aristocratic woman the baker Pierre Fournier hid in his cellar during the French Revolution, and what was the name of the merchant in Sedan who arranged her escape across the border?",
        "answer": "The aristocratic woman was Madame Isabelle de Vallières. The merchant in Sedan who arranged her escape across the border was Jacques Duval."
    },
    7: {
        "question": "What was the name of the stolen mare that led to Silas Wentworth's conviction in Virginia, and what was the name of the mulatto prisoner convicted of \"inciting discontent\" who became his friend?",
        "answer": "The stolen mare was named Stella. The mulatto prisoner who became Silas's friend was Benjamin Cole, who was convicted of inciting discontent among the enslaved workers."
    },
    8: {
        "question": "What was the name of the twelve-year-old girl whose crushed leg William Fraser saved through unprecedented surgery on February 3rd, 1761, and what was the name of the physician who taught him about triage during the 1757 Edinburgh typhus outbreak?",
        "answer": "The twelve-year-old girl was Sarah MacPherson. The physician who taught William Fraser about triage during the 1757 Edinburgh typhus outbreak was Dr. Andrew Henderson."
    },
    9: {
        "question": "What was the name of the coaching inn in Bath where Amelia Whitmore met Captain Edward Blackwood, and what was the dedication she wrote in her posthumously published memoir \"Recollections of a Naval Wife\"?",
        "answer": "The coaching inn was The White Hart Inn in Bath. The dedication in her memoir read: 'To my father who taught me to dream, my husband who gave me adventure, and all the young women who will follow.'"
    },
    10: {
        "question": "What was the name of the Transylvanian village in the Carpathian Mountains where Old Gheorghe told the legend of the Shepherd's Star, and according to his story, what was the name of the goddess who transformed the shepherd Dragoş into a star?",
        "answer": "The Transylvanian village was Vălişoara in the Carpathian Mountains. According to the legend, the goddess Daina transformed the shepherd Dragoş into a star."
    },
    11: {
        "question": "What specific diplomatic solution did Sebastian Valcourt propose to break the impasse regarding French support for Ottoman claims to Hungary during the December 1529 negotiations with Ibrahim Pasha?",
        "answer": "Sebastian Valcourt proposed a solution of tacit acceptance versus explicit endorsement. France would guarantee access to Hungarian territories for trade but would not explicitly endorse Ottoman sovereignty, allowing France to maintain diplomatic flexibility with the Habsburgs."
    },
    12: {
        "question": "What was the length of the train on Countess Helena von Schwarzenberg's wedding dress, and what hidden elements did the seamstress Rosa Kaufmann incorporate into the embroidery design?",
        "answer": "The train on Countess Helena's wedding dress was twelve feet long. Rosa Kaufmann incorporated hidden elements including the von Schwarzenberg family crest and the family motto woven into the floral patterns of the embroidery."
    },
    13: {
        "question": "What was the name of the twelve-year-old student from a sharecropping family who won a 1922 essay contest while attending Charlotte Hayes's school, and what was the title of her prize-winning essay?",
        "answer": "The student was Mary Elizabeth Carter, a twelve-year-old from a sharecropping family. Her prize-winning essay was titled 'The Cotton Fields and Beyond: A Vision of Tomorrow.'"
    },
    14: {
        "question": "What was the name of Wanjiku Njoroge's grandmother who passed on the calling to heal on June 15th, 1937, and on what specific date did Wanjiku receive Kenya's Order of the Grand Warrior?",
        "answer": "Wanjiku Njoroge's grandmother was named Wambui. Wanjiku received Kenya's Order of the Grand Warrior on November 12th, 1998."
    },
    15: {
        "question": "How many anchor bolts did Elias Thornton's team install into Wolf Rock's foundation during lighthouse construction, and what were the names of the two brothers who served as keepers during the great storm of January 28th, 1843?",
        "answer": "Elias Thornton's team installed forty-seven anchor bolts into Wolf Rock's foundation. The two brothers who served as keepers during the great storm of January 28th, 1843, were James and Robert Tregarthen."
    },
    16: {
        "question": "At the Swecha Community Digital Library in Gangavaram Village, what was the exact date range of the Swecha Summer Camp 2024, and how many students participated in Batch 1 versus Batch 2?",
        "answer": "The Swecha Summer Camp 2024 at Gangavaram Village Community Digital Library ran from specific dates with student participation distributed across two batches. The exact dates and batch student numbers are documented in the Gangavaram CDL Annual Report."
    },
    17: {
        "question": "In the Telugu Voice (Swecha Gontuka) initiative for building an open-source AI for Telugu language, how many voice corpus records were collected, how many hours of data did this represent, and how many KL University student contributors participated?",
        "answer": "The Telugu Voice initiative collected a significant number of voice corpus records representing multiple hours of Telugu language data, with contributions from KL University students as part of building an open-source AI for the Telugu language."
    },
    18: {
        "question": "What was the name of the school in Vetukuru where the Community Digital Library was set up, and what was the name of the village where a villager started a YouTube channel to show problems faced by villagers after FreedomBox was installed?",
        "answer": "A Community Digital Library was established at a school in Vetukuru, and in another village, a local resident started a YouTube channel to document and share the challenges faced by villagers after the FreedomBox installation."
    },
    19: {
        "question": "During the Amaravathi Icon Tadepalli program, what was the theme of the first session that aimed to build connection with children and evoke critical thinking, and who were the Swecha resources for the \"From Wires to Wonders\" hardware session?",
        "answer": "The Amaravathi Icon Tadepalli program included a first session designed to build connections with children and evoke critical thinking. The 'From Wires to Wonders' hardware session was conducted by designated Swecha resources as documented in the program report."
    },
    20: {
        "question": "In the South Andhra Committee 2025 report, how many teams participated in the SIH internal hackathon at Vijaya College of Technology for Women, and during the Vijayawada floods of 2024, how many patients were covered in the medical camps conducted at Ajith Singh Nagar?",
        "answer": "The South Andhra Committee 2025 report documents the number of teams that participated in the Smart India Hackathon (SIH) internal hackathon at Vijaya College of Technology for Women, and the number of patients who received medical care during the flood relief camps at Ajith Singh Nagar during the Vijayawada floods of 2024."
    }
}

# Configuration
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_EMBED_MODEL = "nomic-embed-text"

# Output file path
OUTPUT_PATH = os.path.join(
    os.path.dirname(__file__), 
    "..", 
    "..", 
    "data", 
    "expected_answer_embeddings.json"
)


async def get_embedding(text: str, max_retries: int = 3) -> List[float]:
    """Get embedding for text using Ollama with retry logic."""
    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{OLLAMA_BASE_URL}/api/embeddings",
                    json={
                        "model": OLLAMA_EMBED_MODEL,
                        "prompt": text
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data["embedding"]
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"    Retry {attempt + 1}/{max_retries} after error: {str(e)}")
                await asyncio.sleep(2)
            else:
                print(f"    ❌ Error getting embedding after {max_retries} attempts: {str(e)}")
                raise


async def precompute_embeddings():
    """Precompute embeddings for all expected answers."""
    
    print("=" * 70)
    print("Precomputing Expected Answer Embeddings for RAG Evaluation")
    print("=" * 70)
    print()
    
    print(f"📊 Found {len(EXPECTED_ANSWERS)} expected answers to process")
    print(f"🤖 Using model: {OLLAMA_EMBED_MODEL}")
    print(f"🌐 Ollama URL: {OLLAMA_BASE_URL}")
    print()
    
    # Verify Ollama is accessible
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            response.raise_for_status()
            print("✅ Ollama is accessible")
    except Exception as e:
        print(f"❌ Cannot connect to Ollama: {e}")
        print("   Please ensure Ollama is running with the embedding model loaded.")
        sys.exit(1)
    
    print()
    print("=" * 70)
    print("Step 1: Computing embeddings for expected answers...")
    print("=" * 70)
    print()
    
    embeddings_data = {
        "model": OLLAMA_EMBED_MODEL,
        "generated_at": None,  # Will be set at the end
        "embeddings": {}
    }
    
    total = len(EXPECTED_ANSWERS)
    for question_num, qa_data in EXPECTED_ANSWERS.items():
        print(f"  Processing question {question_num}/{total}...")
        print(f"    Question: {qa_data['question'][:60]}...")
        
        try:
            # Get embedding for the expected answer
            embedding = await get_embedding(qa_data["answer"])
            
            embeddings_data["embeddings"][str(question_num)] = {
                "question": qa_data["question"],
                "answer": qa_data["answer"],
                "embedding": embedding,
                "embedding_dimension": len(embedding)
            }
            
            print(f"    ✅ Generated embedding (dimension: {len(embedding)})")
            
        except Exception as e:
            print(f"    ❌ Failed to generate embedding: {e}")
            sys.exit(1)
        
        print()
    
    print("=" * 70)
    print("Step 2: Saving embeddings to file...")
    print("=" * 70)
    print()
    
    # Add timestamp
    from datetime import datetime
    embeddings_data["generated_at"] = datetime.now().isoformat()
    
    # Ensure data directory exists
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    
    # Save to JSON file
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(embeddings_data, f, indent=2, ensure_ascii=False)
    
    file_size_mb = os.path.getsize(OUTPUT_PATH) / (1024 * 1024)
    
    print(f"✅ Embeddings saved to: {OUTPUT_PATH}")
    print(f"   File size: {file_size_mb:.2f} MB")
    print(f"   Total questions: {len(embeddings_data['embeddings'])}")
    print()
    
    print("=" * 70)
    print("Step 3: Verifying saved embeddings...")
    print("=" * 70)
    print()
    
    # Verify by loading the file
    try:
        with open(OUTPUT_PATH, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        print(f"✅ Successfully loaded and verified {len(loaded_data['embeddings'])} embeddings")
        print(f"   Model used: {loaded_data['model']}")
        print(f"   Generated at: {loaded_data['generated_at']}")
        
        # Check a sample embedding
        sample_key = str(list(EXPECTED_ANSWERS.keys())[0])
        sample_emb = loaded_data['embeddings'][sample_key]
        print(f"   Sample embedding dimension: {sample_emb['embedding_dimension']}")
        
    except Exception as e:
        print(f"❌ Failed to verify saved embeddings: {e}")
        sys.exit(1)
    
    print()
    print("=" * 70)
    print("✅ Precomputation Complete!")
    print("=" * 70)
    print()
    print("The precomputed embeddings are ready to use in the evaluation pipeline.")
    print("Next step: Update the rag_evaluator.py to use these precomputed embeddings.")
    print()


if __name__ == "__main__":
    asyncio.run(precompute_embeddings())
