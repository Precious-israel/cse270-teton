import pytest
import json
import random

from build_sentences import (
    get_seven_letter_word,
    parse_json_from_file,
    choose_sentence_structure,
    get_pronoun,
    get_article,
    get_word,
    fix_agreement,
    build_sentence,
    structures,
    pronouns,
    articles
)

# ------------------------------------------------------------------
# get_seven_letter_word
# ------------------------------------------------------------------
def test_get_seven_letter_word_ok(mocker):
    mock_input = mocker.patch('builtins.input', return_value='abcdefg')
    result = get_seven_letter_word()
    assert result == 'ABCDEFG'
    mock_input.assert_called_once_with("Please enter a word with at least 7 letters: ")

def test_get_seven_letter_word_short(mocker):
    mock_input = mocker.patch('builtins.input', return_value='abc')
    with pytest.raises(ValueError):
        get_seven_letter_word()

# ------------------------------------------------------------------
# parse_json_from_file
# ------------------------------------------------------------------
def test_parse_json_from_file_valid(tmp_path):
    test_data = {"key": "value"}
    file_path = tmp_path / "test.json"
    with open(file_path, "w") as f:
        json.dump(test_data, f)
    result = parse_json_from_file(file_path)
    assert result == test_data

def test_parse_json_from_file_not_found():
    with pytest.raises(FileNotFoundError):
        parse_json_from_file("non_existent.json")

def test_parse_json_from_file_invalid(tmp_path):
    file_path = tmp_path / "invalid.json"
    with open(file_path, "w") as f:
        f.write("this is not json")
    with pytest.raises(json.JSONDecodeError):
        parse_json_from_file(file_path)

# ------------------------------------------------------------------
# choose_sentence_structure
# ------------------------------------------------------------------
def test_choose_sentence_structure(mocker):
    mock_choice = mocker.patch('random.choice', return_value=['ART', 'NOUN'])
    result = choose_sentence_structure()
    assert result == ['ART', 'NOUN']
    mock_choice.assert_called_once_with(structures)

# ------------------------------------------------------------------
# get_pronoun
# ------------------------------------------------------------------
def test_get_pronoun(mocker):
    mock_choice = mocker.patch('random.choice', return_value='they')
    result = get_pronoun()
    assert result == 'they'
    mock_choice.assert_called_once_with(pronouns)

# ------------------------------------------------------------------
# get_article
# ------------------------------------------------------------------
def test_get_article(mocker):
    mock_choice = mocker.patch('random.choice', return_value='a')
    result = get_article()
    assert result == 'a'
    mock_choice.assert_called_once_with(articles)

# ------------------------------------------------------------------
# get_word
# ------------------------------------------------------------------
def test_get_word():
    speech_part = ["apple", "banana", "cherry"]
    assert get_word('A', speech_part) == "apple"
    assert get_word('B', speech_part) == "banana"
    assert get_word('C', speech_part) == "cherry"

# ------------------------------------------------------------------
# fix_agreement – all three rules
# ------------------------------------------------------------------
def test_fix_agreement_rule1():
    sentence = ["he", "is", "run", "fast"]
    fix_agreement(sentence)
    assert sentence == ["he", "is", "runs", "fast"]

    sentence = ["she", "was", "jump"]
    fix_agreement(sentence)
    assert sentence == ["she", "was", "jumps"]

    sentence = ["they", "are", "run"]
    fix_agreement(sentence)
    assert sentence == ["they", "are", "run"]

def test_fix_agreement_rule2():
    sentence = ["a", "big", "apple"]
    fix_agreement(sentence)
    assert sentence == ["an", "big", "apple"]

    sentence = ["a", "big", "car"]
    fix_agreement(sentence)
    assert sentence == ["a", "big", "car"]

    sentence = ["a", "small", "elephant"]
    fix_agreement(sentence)
    assert sentence == ["an", "small", "elephant"]

def test_fix_agreement_rule3():
    sentence = ["the", "adj", "noun", "adv", "verb", "prep", "art", "adj", "noun"]
    fix_agreement(sentence)
    assert sentence[4] == "verbs"

    sentence = ["a", "the", "big", "dog", "run"]
    fix_agreement(sentence)
    assert sentence[4] == "run"      # no change because "the" not at index 0

def test_fix_agreement_multiple_rules():
    sentence = ["he", "was", "run", "a", "big", "apple"]
    fix_agreement(sentence)
    assert sentence == ["he", "was", "runs", "an", "big", "apple"]

# ------------------------------------------------------------------
# build_sentence – using real structures and data to test each rule
# ------------------------------------------------------------------
def test_build_sentence_rule1(mocker):
    """PRO = 'he' → verb two words ahead gets an 's'."""
    mocker.patch('build_sentences.get_article', return_value='a')
    mocker.patch('build_sentences.get_pronoun', return_value='he')

    data = {
        "adjectives": ["big"],
        "nouns": ["dog"],
        "verbs": ["run"],
        "adverbs": ["quickly"],
        "prepositions": ["over"]
    }
    seed_word = "AAAAAAA"          # all 'A' → index 0 for every get_word call
    structure = structures[1]      # ['PRO','ADV','VERB','ART','ADJ','NOUN','PREP','ART','ADJ','NOUN']

    result = build_sentence(seed_word, structure, data)
    expected = "He quickly runs a big dog over a big dog"
    assert result == expected

def test_build_sentence_rule2(mocker):
    """'a' followed by a vowel‑starting noun → becomes 'an'."""
    mocker.patch('build_sentences.get_article', return_value='a')
    mocker.patch('build_sentences.get_pronoun', return_value='they')   # not used

    data = {
        "adjectives": ["big"],
        "nouns": ["apple"],          # starts with 'a' → triggers rule2
        "verbs": ["run"],
        "adverbs": ["quickly"],
        "prepositions": ["over"]
    }
    seed_word = "AAAAAAA"
    structure = structures[0]      # ['ART','ADJ','NOUN','ADV','VERB','PREP','ART','ADJ','NOUN']

    result = build_sentence(seed_word, structure, data)
    # Both articles become 'a', both nouns are 'apple', so both 'a' become 'an'
    # No pronoun present, so verb remains 'run' (not 'runs')
    expected = "An big apple quickly run over an big apple"
    assert result == expected

def test_build_sentence_rule3(mocker):
    """'the' at index 0 → verb four words ahead gets an 's'."""
    mocker.patch('build_sentences.get_article', return_value='the')
    mocker.patch('build_sentences.get_pronoun', return_value='they')   # not used

    data = {
        "adjectives": ["big"],
        "nouns": ["dog"],
        "verbs": ["run"],
        "adverbs": ["quickly"],
        "prepositions": ["over"]
    }
    seed_word = "AAAAAAA"
    structure = structures[0]      # ['ART','ADJ','NOUN','ADV','VERB','PREP','ART','ADJ','NOUN']

    result = build_sentence(seed_word, structure, data)
    # First 'the' at index 0 → verb at index 4 gets 's' → 'runs'
    # Second 'the' at index 6 does not trigger rule3
    expected = "The big dog quickly runs over the big dog"
    assert result == expected

def test_build_sentence_general(mocker):
    """A general test that covers the remaining branches (no specific rule needed)."""
    mocker.patch('build_sentences.get_article', return_value='a')
    mocker.patch('build_sentences.get_pronoun', return_value='they')

    data = {
        "adjectives": ["big"],
        "nouns": ["cat"],
        "verbs": ["jump"],
        "adverbs": ["gracefully"],
        "prepositions": ["under"]
    }
    seed_word = "AAAAAAAA"          # 8 letters – enough for all get_word calls in structures[2]
    structure = structures[2]      # ['PRO','ADV','VERB','PREP','ART','ADJ','NOUN','PREP','ART','ADJ','NOUN']

    result = build_sentence(seed_word, structure, data)
    # No rules triggered (PRO='they', ART='a' with noun 'cat' – consonant, no 'the' at index 0)
    # We just check that it returns a non‑empty string and starts with an uppercase letter.
    assert isinstance(result, str)
    assert len(result) > 0
    assert result[0].isupper()