import re

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage


def list_entries():
    """
    Returns a list of all names of encyclopedia entries.
    """
    _, filenames = default_storage.listdir("entries")
    return list(sorted(re.sub(r"\.md$", "", filename)
                for filename in filenames if filename.endswith(".md")))


def save_entry(title, content):
    """
    Saves an encyclopedia entry, given its title and Markdown
    content. If an existing entry with the same title already exists,
    it is replaced.
    """
    filename = f"entries/{title}.md"
    if default_storage.exists(filename):
        default_storage.delete(filename)
    default_storage.save(filename, ContentFile(content))


def get_entry(title):
    """
    Retrieves an encyclopedia entry by its title. If no such
    entry exists, the function returns None.
    """
    try:
        f = default_storage.open(f"entries/{title}.md")
        return f.read().decode("utf-8")
    except FileNotFoundError:
        return None

def lower_entries():
    """ Generate an list on lower case entries"""
    # Get entries list
    entries = list_entries()

    # Create lower case entry
    lower_entries = []

    # Populate lower entry list
    for entry in entries:
        lower_entries.append(entry.lower())

    # Return lower entries list
    return lower_entries

def entry_search(query):
    """ Find a entry in the list of entries"""
    # Get lower entries list
    entries = lower_entries()

    # Convert url parameter to lower
    lower_query = query.lower()

    # Check if the entry is in entries list
    if lower_query in entries:
        # Get entry index and save it's value
        entry_index = entries.index(lower_query)
        original_entries = list_entries()
        return original_entries[entry_index]
    else:
        return None
