---
name: manuscript-humanizer
description: Humanize English prose in journal manuscripts so that it reads as if an experienced language editor had already worked on it. Use this skill whenever the user is drafting, translating (Korean to English), polishing, shortening, or reviewing any part of a paper for submission or revision (abstract, introduction, methods, results, discussion, conclusion, highlights, figure captions, cover letter, response to reviewers), and whenever they say a manuscript sounds like AI, stiff, choppy, or unnatural, or mention humanize, 휴머나이즈, AI 말투, 자연스러운 영어, 논문 영문 작성, 영문 초록, 투고 원고, 영문 교정, 문장 다듬기, English editing, or proofreading, even if they do not name the skill. Also use it before handing any manuscript text to the user as final.
---

# Manuscript humanizer

Here, to humanize a manuscript means to give it the edits that a professional language editor gives. The result should read as if a careful researcher had written it for colleagues, with every fact and every claim intact.

Machine-drafted academic prose sounds unnatural for three reasons, and each has its own remedy.

- **It is compressed.** The draft drops articles, leaves out repeated nouns and verbs, chains clauses with colons and semicolons, and coins hyphenated compounds. Rules 1, 2, and 7 restore what is missing.
- **It performs.** The draft uses punchy short sentences, colon reveals, idioms, and "X, not Y" endings where a plain statement would do. Rules 1, 2, 5, and 6 replace them.
- **It uses stock phrases.** Expressions such as "plays a crucial role" and "underscores the importance of" fill space without adding a fact. Rule 6 removes them.

The rules for the first two come from one manuscript that a professional editor revised, compared with its draft sentence by sentence. The stock phrases come from general knowledge of AI-written text, because the draft behind this skill contained few of them.

That comparison also showed what happens when a compressed sentence reaches an editor: some sentences were misunderstood and came back with a different meaning. A humanized sentence must therefore be natural and also impossible to parse two ways.

The example sentences in this skill are invented. They come from a fictitious study of display cases in a museum, and they reproduce the types of edit and misreading that were observed.

## How to use this skill

1. **Check the target journal first.** Spelling variety, word and abstract limits, heading style, and reference style come from the journal's guide and override the defaults below. If the guide is not at hand, use the defaults and tell the user which ones you assumed.
2. **Draft or revise section by section** using the rules in this file. When translating from Korean, read "Translating from Korean" below before starting.
3. **Run the mechanical check** on the text: `python scripts/check_style.py <file.md|.txt|.docx>`. It finds surface patterns, including common stock phrases. Look at each flagged sentence, and keep the construction when it is right.
4. **Read for sound, then for ambiguity.** First read each paragraph as a colleague would, and rewrite whatever sounds staged, choppy, or generic (rules 6 and 10). Then reread it as an editor from a neighboring field would, and ask whether any phrase can be parsed two ways. `references/misreadings.md` lists the constructions that are easily misread and a safe rewrite for each. Read it the first time you use this skill in a session.
5. **Confirm nothing factual moved.** When revising or translating, every number, unit, citation, and claim in the source must be in the result, and nothing may be added. The one exception is a sentence that rule 6 removes because it states no fact; list each such cut for the author. Compare the two versions with `python scripts/compare_facts.py <source> <revised>`, which lists numbers, units, citations, and figure or table callouts that disappeared, appeared, moved, or changed; the source may be Korean. Check each listed item against the source, and correct the revision unless the difference is intended.
6. **Confirm the meaning did not move.** An empty list from step 5 does not show that the meaning is intact, because "may cause" and "causes" contain the same numbers. Read the two texts side by side, one sentence at a time, and check five things.
   - **Certainty.** "May", "suggests", and "is likely to" are as strong as before, and no "demonstrates" or "clearly" has appeared. "Indicates" has not become "shows".
   - **Negation.** Every "not", "no", and "none" still denies the same thing.
   - **Conditions and scope.** "In winter", "for open cases", "only", "most", "some", "in part", and "in our sample" are still attached to the statement that they limit.
   - **Attachment.** Each value belongs to the same group, and each citation or callout supports the same statement.
   - **Relations.** Cause, contrast, and sequence are the ones that the source states. "Was associated with" has not become "resulted from" or "led to", and "contributed to" has not become "caused".

   Restore whatever moved. Then tell the user what you changed, what you left alone, and which questions remain (see rule 10).

`references/before-after.md` holds paired examples for each rule. Read it when a rule here is not enough to decide a case.

## Rules

### 1. Write the whole sentence

Compression is the root problem, so resist it even under a word limit. If the text is too long, cut content or move it to supplementary material. Do not cut articles, connectors, or repeated nouns to save words.

- **Use articles as ordinary prose does.** Write "the loggers", "the lid type", "at the closing time". A noun that refers to something already introduced or uniquely identified takes "the". Missing articles were among the most frequent corrections.
- **Name the referent.** Write "5 of the 22 readings changed", not "5 of 22 did". A bare "it", "they", "those", "ones", or "there" is fine when only one noun could be meant. When two could, use the noun again or a demonstrative with a noun ("these cases", "this limit").
- **Repeat the verb in parallel clauses.** Write "The sealed cases failed twice, and the vented cases failed five times", not "The sealed cases failed twice and the vented five times".
- **Complete predicates and quantities.** Write "subject to inspection", "the number of alarms", "the correlation coefficient", "4% and 7%, respectively".
- **Open with a full clause, not a bare participle.** Write "When the alarm was used alone, it missed…" and "Because we lacked calibration records, we…", not "Used alone, the alarm…" or "Lacking calibration records, we…". A fronted participle hides its subject, and readers attach it to the wrong noun.
- **Avoid very short, punchy sentences.** "Two problems remain." is better as "However, previous studies leave two problems unresolved." A topic sentence should name its subject and its link to the previous paragraph.

### 2. One idea per sentence

- **Use a colon only to introduce a list, a definition, or a quotation.** Do not use it as a general "namely" or "because" between two clauses. Editors tend to replace such colons with semicolons or periods.
- **Use a semicolon only between two closely related independent clauses, or to separate list items that contain commas.** If a sentence has two semicolons outside a citation, split it.
- **Keep the subject next to its verb.** Do not place a long appositive between them. State the count first, then list the items: "Two kinds of case were tested: one sealed with a gasket and one vented through a filter."
- **Give each action its own clause.** "The seals were tested on a year of readings and 240 objects inspected by hand" is two sentences: what was tested, and what was inspected. Steps of one procedure that share a subject still belong in one sentence: "We cleaned the glass, replaced the seals, and restarted the loggers."
- **Put figure and table callouts at the end of the sentence or in their own sentence.** A parenthesis in the middle of a clause invites the reader to attach it to the wrong words.
- **End listed research questions with question marks,** and introduce them with a phrase such as "through the following questions:".

### 3. Connect sentences formally

- **Do not begin a sentence with And, But, Yet, So, or Or.** Use However, Therefore, Thus, Hence, Meanwhile, In addition, or In contrast, followed by a comma, or join the clauses.
- **Replace ", so" with "; therefore," or start a new sentence with "Therefore,".**
- **Place the connector first.** Write "Therefore, we treated the two wings separately", not "We therefore treated…".
- **Do not create a relation that the source does not state.** "Therefore" claims that one thing follows from another. If the source only places two facts side by side, leave them side by side, and ask the author when the link seems to be missing.
- **Use a connector only where the relation between two sentences would otherwise be unclear.** A paragraph in which every sentence opens with However, Therefore, or Thus reads as mechanical.
- **Use "because" for cause and "since" for time.** Use "whereas" or "while" for contrast, and "although" for concession.

### 4. Choose tense by what the sentence reports

- **Past tense** for what this study did and found: methods, data handling, results, and the statement of aims ("We placed…, recorded…, and compared…").
- **Present tense** for established knowledge, definitions and equations, what a figure or table shows, and what the findings imply or recommend ("Paper absorbs moisture quickly", "Seals should be checked after each opening").
- Keep one tense within a paragraph unless the kind of statement changes. Do not move a definition or a recommendation into the past, because that changes its meaning.

### 5. Prefer the plain formal word

Idioms, phrasal verbs, and metaphors are the words an editor replaces, and the ones most often replaced wrongly. Choose the standard academic verb the first time.

| Avoid | Prefer |
|---|---|
| decides, sets | determines, defines |
| enter (a list, a program) | are included in |
| stands in for | represents |
| take into account, with regard to | consider, considering |
| a mix of | a combination of |
| kept, keeps | maintained, retains |
| told apart | distinguished |
| grew out of | was developed from |
| lets | allows |
| gives, gave (a table, a value) | lists, provides |
| rises, a raise | increases, an increase |
| needs | requires |
| main | primary |
| chosen | selected |
| about (with a number) | approximately |
| against (in comparisons) | compared with, versus |
| inside | within |
| on the basis of | based on |
| is (for a symbol) | denotes |
| as well (sentence-final) | also (before the verb) |
| on request, as needed | upon request, as required |

Figurative phrases such as "casting a wider net", "at hand", "a foothold", and "spread thin" should be written literally.

One caution runs the other way. **Do not replace a term of art with a plainer word.** "Relative humidity", "purposive sampling", and "statistically significant" each carry a precise meaning; "humidity", "selection", and "important" do not. Protect such terms by defining them at first use (see rule 7).

### 6. State the point without staging it

A sentence should add a fact, a reason, or a limit. The patterns below signal importance without adding any of these. `references/ai-phrasing.md` has paired examples and says when each pattern is worth keeping.

- **Contrast endings ("X, not Y").** The draft behind this skill used them ten times in the main text, and the editor rewrote more than half. Give the positive claim alone, or turn the negative half into a clause of its own. Keep the contrast when readers would otherwise assume the rejected half.
- **Inflated significance.** Replace "plays a crucial role in", "is pivotal to", "underscores", "sheds light on", and "paves the way for" with what the thing does, and give the number if there is one.
- **Trailing -ing comments.** Delete endings such as ", highlighting the importance of regular checks", or make them a sentence with its own evidence.
- **Reflex triads.** Three adjectives or nouns are often two ideas and a filler. Keep three items when there are three.
- **Additive openers.** Moreover, Furthermore, and Additionally at the head of successive sentences turn a paragraph into a list. Order the sentences so that the link is clear, and keep at most one.
- **Empty framing.** Remove "It is important to note that", "In today's world", and "This section discusses".
- **Vague authority.** "Studies have shown" needs a citation. Never invent one. Ask the author, or list the sentence as unsupported.
- **Generic closers.** "Further research is needed" and "These findings have important implications" say nothing until they name the research or the implication. If the source does not name it, cut the sentence and tell the author what you cut. If the cut leaves a caveat stranded at the end of the paragraph, move the caveat next to the result that it qualifies.
- **Evaluative openers.** Delete Notably, Importantly, Interestingly, and Ultimately at the head of a sentence. If the source says why the point matters, state that reason. Overall is fine before a total or a summary value.
- **Dressed-up "is" and "has".** Write "is" for "serves as" or "stands as" and "has" for "boasts", unless the object really performs that function ("one case served as a control").
- **Padding.** Write "because" for "due to the fact that" and "affected" for "had an effect on". Use the verb when a noun hides the action: "we compared the readings", not "a comparison of the readings was conducted".
- **Dashes.** Use commas, parentheses, or a new sentence in place of most em dashes. En dashes in number ranges stay.

Academic prose has habits that resemble these patterns and are correct. Keep hedges that match the strength of the evidence ("may", "suggests"), the passive voice in methods, statements of limits, and technical terms such as "robust standard errors" and "statistically significant".

### 7. Fix the terms

- **Define every coined or field-specific term once, in a full sentence, and then use exactly that form.** Do not vary it for elegance and do not shorten it later.
- **Choose terms that cannot be read as another part of speech.** "Added checks" can be read as "we added checks", "a limit raise" as "a limit raises", and "subject" as the noun "subjects". Prefer "additional checks", "raising the limit" or "a higher limit", and "subject to inspection".
- **Avoid stacking hyphenated nouns as modifiers.** "The overnight-drift condition" and "seal-age effects" lose their hyphens and their sense in editing. Write "the condition on overnight drift" or define the label when you introduce it.
- **Use one spelling and one capitalization for each term everywhere,** including the title, abstract, highlights, tables, and figures: "Phase 1" throughout, "Case A" throughout, "sub-sample" or "subsample" but not both.

### 8. Mechanics

- **Serial comma:** "paper, leather, and textile"; "1, 2, or 3".
- **Comma after an introductory phrase:** "In winter,", "At noon,", "For open cases,", "Since March 2019,", "Meanwhile,".
- **"That" for restrictive clauses and ", which" for non-restrictive ones.**
- **Numbers:** spell out one to nine in running prose when they are not measurements or statistics ("two floors", "three visits"); use numerals from 10 up and for all values with units or percentages; never start a sentence with a numeral; write "two-thirds", "approximately 60%", and "from 2015 to 2018" in running text.
- **Abbreviations:** define each at first use in the abstract and again in the main text; write "Article 12", not "Art. 12", in running text.
- **Hyphens:** hyphenate an established compound modifier before its noun ("mixed-material objects", "low-light rooms", "two-thirds"); close common prefixes in American usage ("subsample", "cutoff", "nonlinear") unless the journal uses British spelling.
- **Generic count nouns usually read better in the plural:** "routine inspections", "no studies", "site visits".

### 9. Section notes

- **Abstract.** Problem in one sentence; then "Using [case and data], we examined…"; methods in one or two sentences with one action each; results with their numbers; one closing sentence on the implication. Stay inside the limit by choosing fewer results, not by compressing sentences.
- **Introduction.** The first sentence should be one plain statement with no colon expansion. Signal the gap with "However,". State aims in the past tense.
- **Methods and results.** Use "we" with a past-tense verb, or the past passive. Give stages, rules, and data sets a grammatical agent ("In Phase 1, we recorded…"), not "Phase 1 records…".
- **Discussion and conclusion.** Many readers jump to the conclusion, so it must stand alone. Restate each key term in ordinary words, replace colon constructions with full sentences, and state the implication of each result as a direct claim ("Therefore, cases whose readings are close to the limit should be inspected.").
- **Highlights and captions.** Apply the same rules; highlights have a character limit, so choose one claim per bullet.
- **Declarations.** Keep the publisher's prescribed wording for the AI-use, data-availability, and competing-interest statements, and make sure each one describes what was actually done. Humanizing a text does not change who or what drafted it, so a declaration of AI use stays accurate and complete after the edit. If the user wants the declaration weakened, or wants a text tuned to pass an AI detector, say that this skill does not do that, and offer to edit for readability.

### 10. Do not overcorrect

A careful professional edit made the text only about 1.5% longer. That is the scale to aim for. The cure for compression is to restore the missing words. It is not to add sentences, and a text that follows every rule above can still be stiff and long. Read the result once more as a whole; if it sounds like a checklist was applied, relax it.

- **Length.** A revision should usually grow by no more than about 10%. A heavily compressed source may need more, and clarity takes priority there. A source full of stock phrases will shrink, which is fine as long as no fact is lost. If ordinary prose grows by more than 10%, look for sentences that were split without need, noun phrases repeated in full, and connectors that add nothing. Report the word count before and after.
- **Sentence length.** Most sentences should run 15 to 30 words. Split a sentence when it carries two findings or needs a second semicolon, not merely because it is long. Let the length vary with the content, because a run of sentences of one length sounds mechanical.
- **Repetition.** Give a defined term in full at its first mention in a paragraph. After that, a shorter form ("these cases", "this limit") is clearer than the full phrase in every sentence, provided only one referent is possible.
- **Voice.** Keep the author's own choices of emphasis, order, and terminology when they are clear. Rewrite a sentence because a reader would stumble on it, and leave the others alone.
- **Unclear sources.** When a source sentence can be read in two ways and the context does not settle which one is meant, do not choose silently. Keep the wording close to the source, and list both readings as a question for the author.
- **Additions.** Do not add content that the source does not contain. If a journal would expect something that is missing, such as a scientific name, a country, or a citation, list it for the author and leave the text as it is.

## Translating from Korean

Korean sentences leave out subjects, articles, and number, and they chain clauses with connective endings. Decide each of these explicitly instead of carrying the omission into English.

- Supply the subject of every clause ("we", "the logger", "the table"). If the Korean allows two subjects, ask the author.
- Keep the certainty of the ending: "‑ㄹ 수 있다" is "may" or "can", "‑로 보인다" is "appears to", and "‑로 판단된다" is a judgment ("we consider"), not a proven result.
- Decide singular or plural and definite or indefinite for every noun.
- Split a long Korean sentence at a connective ending (‑고, ‑며, ‑으나, ‑므로) when the clauses report different things. Keep consecutive steps of one procedure in one sentence.
- Translate the meaning of four-character and nominal compounds into a clause; do not mirror them as hyphenated noun stacks.
- Keep official English names for laws, agencies, and instruments, and give the official name at first use.

## When an edited manuscript comes back

A professional edit is not a model to copy line by line. In the edit behind this skill, the meaning changed or the grammar broke in more than fifty places, and almost every one of them sat on a compressed or idiomatic construction in the draft. That is why the rules above matter.

When the user shows an edited manuscript, read it from beginning to end against the source, sentence by sentence. Checking only the tracked changes misses places where a small edit shifted the meaning of the whole sentence. Report every such place, and suggest a corrected sentence for it.
