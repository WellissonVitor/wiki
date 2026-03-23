import markdown2

from django import forms
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from random import choice

from . import util

class SearchForm(forms.Form):
    query = forms.CharField(
        label="",
        widget=forms.TextInput(attrs={
            "class":"search", 
            "placeholder":"Search Encyclopedia"
        })
    )

class NewPage(forms.Form):
    title = forms.CharField(
        label="Page Title",
        widget=forms.TextInput(attrs={
            "class":"form-text w-50"
        }),
        required=True
    )
    content = forms.CharField(
        label="Content",
        widget=forms.Textarea(attrs={
            "class":"form-text w-50 h-100"
        })
    )

class EditPage(forms.Form):
    title = forms.CharField(
        widget=forms.HiddenInput(),
        required=True,
    )
    content = forms.CharField(
        label="",
        widget=forms.Textarea(attrs={
            "class":"form-text w-50 h-100"
        })
    )

def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry(request, name):
    # Find entry in list of entries
    entry = util.entry_search(name)

    # Return entry page and it's markdown converted to html
    if entry:
        return render(request, "encyclopedia/entry.html", {
            "title": entry,
            "entry": markdown2.markdown(util.get_entry(entry))
        })
    
    # If the entry is not on the list return an error page
    else:
        return render(request, "encyclopedia/error.html", {
            "title": name,
            "entries": util.list_entries()
        })
    
def search(request):
    # Get user's query
    if request.method == "POST":  
        # Populate search form with user's input and check validation
        form = SearchForm(request.POST)
        if form.is_valid():
            query = form.cleaned_data["query"]

            # Render entry page if query exists in entries list
            entry = util.entry_search(query)
            if entry:
                return HttpResponseRedirect(reverse('entry', args=[entry]))
            
            # Return a list of entries that has correspondences with query
            else:
                # Get entries and lower entries list
                entries = util.list_entries()
                lower_entries = util.lower_entries()
                lower_query = query.lower()

                # Check and append query correspondences to the list of matching entries
                matching_entries = []
                for list_entry in lower_entries:
                    if lower_query in list_entry:
                        entry_idex = lower_entries.index(list_entry)
                        matching_entries.append(entries[entry_idex])
                
                return render(request, "encyclopedia/search.html", {
                    "query": query,
                    "matching_entries": matching_entries
                })
            
    return HttpResponseRedirect(reverse('index'))
            
def new_page(request):
    # If post method, get new form data and it's values
    if request.method == "POST":
        form = NewPage(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"].capitalize()
            content = form.cleaned_data["content"].capitalize()
            entry = util.entry_search(title)

            # Check if the page already exists and add an error to title check if so
            if entry:
                form.add_error("title", f"{entry} page is already on the wiki")
                return render(request, "encyclopedia/new_page.html", {
                    "form": form
                })
            # Save and redirect if the page didn't exist
            else:
                util.save_entry(title, content)
                return HttpResponseRedirect(reverse('entry', args=[title]))

    return render(request, "encyclopedia/new_page.html", {
        "form": NewPage()
    })

def edit_page(request, name):
    if request.method == "POST":
        form = EditPage(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            content = form.cleaned_data["content"]
            util.save_entry(title, content)
            return HttpResponseRedirect(reverse('entry', args=[title]))

    
    return render (request, "encyclopedia/edit.html", {
        "page": name,
        "form": EditPage(initial={"title":name, "content":util.get_entry(name)})
    })

def random_page(request):
    # Get a random entry from the list of entries and return the entry page
    entry = choice(util.list_entries())
    return HttpResponseRedirect(reverse('entry', args=[entry]))