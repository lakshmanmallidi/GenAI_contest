# RAG Query Test Results Summary

## Test Execution Details

**Test Date:** 2026-02-14 07:02:31
**Script:** `Backend/app/scripts/test_rag_simple.py`
**Results File:** `Backend/data/rag_query_test_results.json`

## Database Information

- **Database Path:** `Backend/data/company_policies_db`
- **Collection Name:** `company_policies`
- **Total Documents:** 466 documents
- **Embedding Model:** nomic-embed-text (768 dimensions)

## Test Questions (5 Sample Questions)

1. **Q1 (ID: 1):** What was the exact monthly salary offered to Eleanor Whitmore for the lighthouse keeper position at Cape Meridian?
   - **Expected:** forty-two dollars per month

2. **Q5 (ID: 5):** What notation did historians discover in 1998 on the margins of Mateo Cardoso's 1505 chart?
   - **Expected:** IC fecit (Isabella Cardoso made this)

3. **Q10 (ID: 10):** What was the name of the Transylvanian village in the Carpathian Mountains?
   - **Expected:** Vălişoara

4. **Q16 (ID: 16):** What was the schedule of Swecha's Digital Literacy Summer Camp?
   - **Expected:** 9 AM to 12 PM computer fundamentals, 2 PM to 5 PM project workshops

5. **Q20 (ID: 20):** What was the name of Swecha's collaborative community mapping project?
   - **Expected:** Community Digital Mapping Initiative

## Test Results

### Execution Status
- ✅ All 5 questions processed successfully
- ✅ Retrieved 5 relevant documents for each question
- ✅ Computed similarity scores for all results
- ✅ Results saved to JSON file

### Retrieved Documents
Each question retrieved 5 documents from the database with:
- Document source (e.g., `story_02_the_clockmakers_daughter.txt`)
- Distance metric (L2 distance from query embedding)
- Similarity score (converted from distance)
- Full content of matched document chunk

### Sample Retrieved Results

**Question 1 - Top 3 Sources:**
1. story_02_the_clockmakers_daughter.txt (Distance: 446.11)
2. story_02_the_clockmakers_daughter.txt (Distance: 446.13)
3. story_02_the_clockmakers_daughter.txt (Distance: 446.23)

**Question 5 - Top 3 Sources:**
1. story_02_the_clockmakers_daughter.txt (Distance: 430.12)
2. story_18_the_vineyard_keepers_daughter.txt (Distance: 430.85)
3. story_03_the_merchant_of_silk_road.txt (Distance: 430.94)

## Observations

### Database Coverage
- ✅ Historical story questions (Q1, Q5, Q10) retrieve from story text files
- ⚠️ Swecha-related questions (Q16, Q20) do not retrieve Swecha PDF content
  - This suggests Swecha PDFs may not be embedded in the current database
  - Questions 16-20 need Swecha content to be properly indexed

### Similarity Scores
- Current scores show 0.0% similarity across all results
- This is due to large L2 distances (430-505 range) vs. max_distance threshold (2.0)
- The similarity calculation formula may need adjustment for this embedding space:
  ```python
  max_distance = 2.0  # May need to be higher (e.g., 600-800)
  similarity = max(0.0, 1.0 - (distance / max_distance))
  ```

### Queries Tested From 20-Question Set
- Question 1: Eleanor Whitmore salary/storm date
- Question 5: Isabella Cardoso map notation
- Question 10: Transylvanian village name
- Question 16: Swecha summer camp schedule
- Question 20: Swecha mapping project name

## Output Files Created

1. **`rag_query_test_results.json`** (Generated: 2026-02-14 07:02:31)
   - Complete test results with all 5 questions
   - 232 lines of JSON data
   - Includes test metadata, questions, retrieved documents, and scores

2. **`test_rag_simple.py`**
   - Reusable test script for RAG queries
   - Can be modified to test different questions
   - Saves results to JSON automatically

## Next Steps

1. **Improve Swecha Coverage:** Ensure Swecha PDF content is properly embedded in ChromaDB
   - Verify `swecha_pdf/` files are processed by `setup_rag_db.py`
   - Re-run database setup if needed

2. **Adjust Similarity Calculation:** Update max_distance threshold to match actual embedding space
   - Current distances: 430-505
   - Suggested max_distance: 600-800 for meaningful scores

3. **Test All 20 Questions:** Expand test to cover full question set
   - Modify `TEST_QUESTIONS` list in script
   - Generate comprehensive results for all questions

4. **Validate Expected Answers:** Compare retrieved content against expected answers
   - Questions 1-15: Historical story details
   - Questions 16-20: Swecha organization activities

## Files Reference

- **Test Script:** [Backend/app/scripts/test_rag_simple.py](Backend/app/scripts/test_rag_simple.py)
- **Results File:** [Backend/data/rag_query_test_results.json](Backend/data/rag_query_test_results.json)  
- **Database:** [Backend/data/company_policies_db/](Backend/data/company_policies_db/)
- **Precomputed Embeddings:** [Backend/data/expected_answer_embeddings.json](Backend/data/expected_answer_embeddings.json)
