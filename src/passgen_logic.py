from random import randint, sample


# Generates a string based on chosen character sets using (random)
def func_pwgen(
    pass_len,
    add_upper,
    add_lower,
    add_digits,
    add_bracket_symbols,
    add_quote_symbols,
    add_dot_symbols,
    add_line_symbols,
    add_op_symbols,
    add_misc_symbols,
    custom_include,
    custom_exclude,
):
    # Characters derived from all 95 ASCII characters, excluding the SPACE character
    char_sets = {
        "letters_lower" : "abcdefghijklmnopqrstuvwxyz",
        "letters_upper" : "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "digits" : "0123456789",
        # Splitting symbols set into more specific groups
        "bracket_symbols" : "[{()}]",
        "quote_symbols" : "\"'",
        "dot_symbols" : ".,:;",
        "line_symbols" : "/\\|_-",
        "op_symbols" : "<>*+!?=",
        "misc_symbols" : "#$%&@^`~",
    }
    # Assume all toggles unlocked before checks
    toggle_lock_states = {
        "letters_lower" : False,
        "letters_upper" : False,
        "digits" : False,
        "bracket_symbols" : False,
        "quote_symbols" : False,
        "dot_symbols" : False,
        "line_symbols" : False,
        "op_symbols" : False,
        "misc_symbols" : False,
    }

    current_charset = ""
    fallback_flag = False

    if add_lower == True:
        current_charset += char_sets["letters_lower"]

    if add_upper == True:
        current_charset += char_sets["letters_upper"]

    if add_digits == True:
        current_charset += char_sets["digits"]

    if add_bracket_symbols == True:
        current_charset += char_sets["bracket_symbols"]

    if add_quote_symbols == True:
        current_charset += char_sets["quote_symbols"]

    if add_dot_symbols == True:
        current_charset += char_sets["dot_symbols"]

    if add_line_symbols == True:
        current_charset += char_sets["line_symbols"]

    if add_op_symbols == True:
        current_charset += char_sets["op_symbols"]

    if add_misc_symbols == True:
        current_charset += char_sets["misc_symbols"]


    # Using set() ignores duplicate entries
    if len(custom_include) >= 0:
        # Adding user-typed characters to current_charset
        current_charset_temp = set(current_charset)
        custom_include_temp = set(custom_include)
        current_charset_temp |= custom_include_temp
        current_charset = "".join(current_charset_temp)


    if len(custom_exclude) >= 0:
        # Blocking user-typed characters from being included
        current_charset_temp = set(current_charset)
        custom_exclude_temp = set(custom_exclude)

        for charset, value in char_sets.items():
            # Check if current character set is a subset of the exclusion field
            if set(value) <= set(custom_exclude_temp):
                toggle_lock_states[charset] = True

        current_charset_temp -= custom_exclude_temp
        current_charset = "".join(current_charset_temp)

    if len(current_charset) == 0:
        current_charset += char_sets["letters_upper"]
        fallback_flag = True

    # print(current_charset)

    generated_pw = "".join([current_charset[randint(0,len(current_charset)-1)] for _ in range(pass_len)])
    return generated_pw, toggle_lock_states, fallback_flag



def func_ppgen(
    word_count,
    separator_char,
    wordlist_dir,
    format_option,
):

    # Generates wordlist variable from eff_large.wordlist
    with open(f"{wordlist_dir}", "r") as wordlist_file:
        current_wordlist = [line.strip() for line in wordlist_file]

    chosen_words = sample(current_wordlist, word_count)

    # Formatting: Capitalise First Letter
    if format_option == 0:
        chosen_words = [word.capitalize() for word in chosen_words]
    # Formatting: All Uppercase
    elif format_option == 1:
        chosen_words = [word.upper() for word in chosen_words]
    # Formatting: All Lowercase
    elif format_option == 2:
        chosen_words = [word.lower() for word in chosen_words]

    # Generates passphrase and marks separator indices for highlighting
    generated_pp = ""
    separator_indices = []
    index = 0

    for i, word in enumerate(chosen_words):
        generated_pp += word
        # move index after current word (where separator will be added)
        index += len(word)
        # if not index of last word, separator follows
        if i < len(chosen_words) - 1:
            separator_indices.append(index)
            # move index after separator so len(generated_pp) accounts for separator
            index += len(separator_char)
            generated_pp += separator_char

    return generated_pp, separator_indices

    # Attention-Output-Petri-Finalize
