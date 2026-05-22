"""FastAPI in one file — the atomic primer.

The complete FastAPI mental model in one executable file: how to declare
an endpoint, what an endpoint IS, what CRUD means, how CRUD maps to HTTP
verbs, what Pydantic does for you, and the dual server/client nature of
a real FastAPI app.

Install:  python3 -m venv venv && source venv/bin/activate
          pip install -r requirements.txt
Run:      uvicorn main:app --reload
Open:     http://localhost:8000/docs   <- FastAPI's auto-generated explorer
"""
from fastapi import FastAPI
from pydantic import BaseModel

# Every web application needs two things working together: code that
# describes what to do when a request arrives, and a process that
# listens on the network so requests can actually arrive in the first
# place. FastAPI does the first job; uvicorn does the second. We are
# about to set up the first one.
#
# Quick aside on the vocabulary. HTTP (HyperText Transfer Protocol) is
# the agreed-on language that browsers and servers use to talk to each
# other across the internet — every time you open a web page, your
# browser is making HTTP requests under the hood. A "port" is a
# numbered channel on a computer that programs use to send and receive
# network traffic — think of your computer as a building, and each port
# as a specific door into it. Different programs listen at different
# door numbers so they don't collide. Web servers on the public
# internet traditionally listen on port 80; for local development we
# use port 8000 because it's high enough not to clash with anything
# already on your machine.
#
# The line below creates an empty FastAPI application — think of it as
# an empty switchboard with no calls wired up yet. The rest of this
# file is us wiring calls (we call them "endpoints") into that
# switchboard. Later, when you run `uvicorn main:app --reload` in the
# terminal, uvicorn picks up this `app` object and starts listening for
# HTTP requests on port 8000 of your machine.
#
# That command is worth parsing while you are here:
#
#     uvicorn      <- the program that does the listening
#     main         <- the file to look in: `main.py` without the `.py`
#     :app         <- the variable name inside that file (the very
#                     line below: `app = FastAPI()`)
#     --reload     <- watch the file for changes; auto-restart uvicorn
#                     when you save
#
# So `uvicorn main:app` reads as: "uvicorn, go find the variable named
# `app` inside the file `main.py`." Once it finds the FastAPI object,
# it starts running it.
app = FastAPI()


# When an HTTP request arrives from the internet, what your app
# actually receives is raw text — usually JSON. JSON (JavaScript Object
# Notation) is the standard text format for sending structured data
# over the web; if you've seen a Python dictionary, JSON looks almost
# identical — `{"name": "Singapore", "price": 5.0}` — just written as
# a plain string rather than a Python object in memory.
#
# Before your code can do anything useful with that incoming text,
# something has to read it, check that it makes sense, and turn it into
# a Python object you can actually work with. That something is
# Pydantic.
#
# The class below is a declaration. You are telling FastAPI: "any item
# coming in should have a `name` that is a string, and a `price` that is
# a number." When a request arrives, FastAPI compares the incoming JSON
# against this shape automatically.
#
# If the shape doesn't match — say `price` arrives as `"abc"` instead of
# a number — FastAPI rejects the request with a status code of 422.
#
# Quick aside on status codes: every HTTP response carries a three-digit
# number that reports the outcome of the request. The 200-range means
# success (200 = "OK, here is what you asked for"). The 400-range means
# the client — the thing that sent the request — sent something wrong
# (404 = "you asked for a page that does not exist"; 422 = "I understood
# your request but the body you sent does not match what I expected").
# The 500-range means the server itself broke (500 = "I crashed trying
# to handle this"). Pydantic validation failure is always a 422.
#
# The crucial part: this rejection happens BEFORE your function code
# ever runs. You never have to write defensive type-checks inside your
# Python functions; the boundary enforces them for you. (Try sending
# bad data in /docs in a minute — you will see exactly this 422.)
class Item(BaseModel):
    name: str
    price: float


# We need somewhere to put the items people send us. A real application
# would store them in a database that survives restarts (the course gets
# to that in Module 5). For now we use the simplest thing that works: a
# Python list that lives in the running server's memory.
#
# The trade-off is honest: as soon as you stop uvicorn, this list
# disappears, and the next time you start the app, you are back to
# empty. That would never be acceptable for a real product. It is fine
# here because right now the point is to see the SHAPE of the API, not
# how data is stored.
items: list[Item] = []


# ── CRUD: the four things every data application does ────────────────
# Almost every application that manages data ends up doing the same four
# things, over and over: it adds new data, it reads existing data, it
# changes existing data, and it removes data. Computer science has a
# name for that quartet — CRUD. Create, Read, Update, Delete.
#
# When you expose those four actions over the web using HTTP, the HTTP
# protocol gives you a verb for each one:
#
#     Create  ->  POST       you POST a new thing into existence
#     Read    ->  GET        you GET something to look at it
#     Update  ->  PUT        you PUT a change in place of the old value
#     Delete  ->  DELETE     you DELETE something
#
# Each of those four actions happens at an "endpoint" — a URL path on
# your server. Endpoints are like doors into your application; each
# one accepts certain verbs and runs certain code.
#
# Take a familiar example. Imagine a website at www.myappwebsite.com.
# That base URL is the address of the site itself; everything AFTER
# the slash is a "path" — the specific door into a specific room of
# the site:
#
#     www.myappwebsite.com/         -> the landing page (also called
#                                      the index or home page; the
#                                      bare "/" is where your browser
#                                      goes by default when you type
#                                      just the domain name)
#     www.myappwebsite.com/login    -> the login page
#     www.myappwebsite.com/profile  -> the logged-in user's profile
#     www.myappwebsite.com/items    -> a list of items
#
# Each path above is a separate endpoint on the same site. The domain
# (www.myappwebsite.com) is the building; each path after the slash
# is a different door, leading to a different room.
#
# In this primer, you do not have a public domain — your "domain" is
# `localhost:8000` because that's where uvicorn is running the app on
# your laptop. So http://localhost:8000/ is your landing page, and
# http://localhost:8000/items is your items endpoint. Same idea, just
# running on your own machine instead of out on the public internet.
#
# Your job, building a FastAPI app, is to decide which doors (paths)
# your app has, and which HTTP verbs each door accepts. Below, you
# will see we set up two doors: "/" (just the landing page), and
# "/items" (which accepts all four CRUD verbs — POST to create, GET
# to read, PUT to update, DELETE to remove).
#
# In the routes below, look at the lines starting with `@app.get(...)`,
# `@app.post(...)`, and so on. Those `@`-prefixed lines are called
# DECORATORS — Python syntax for attaching extra behaviour to a function
# without changing the function itself. The decorator runs first and
# wraps the function in whatever it needs. In FastAPI, each decorator
# is the WIRE between a (verb, path) pair and the Python code that
# should run. It reads: "when an HTTP <verb> request arrives at
# <path>, call this function and send back whatever it returns."
# ──────────────────────────────────────────────────────────────────────

@app.get("/")
def landing():
    return {"message": "hello api"}


# What just happened with that `return`?
#
# The function above returned a regular Python dictionary —
# `{"message": "hello api"}`. But the text your browser receives at
# http://localhost:8000/ is JSON, not a Python object. FastAPI did
# something on the way OUT that mirrors what Pydantic did on the way
# IN.
#
#   Request side:  incoming JSON text  ->  Pydantic parses it
#                  ->  your function receives a Python object.
#   Response side: your function returns a Python object
#                  ->  FastAPI serializes it to JSON text
#                  ->  the browser receives that text in the HTTP
#                      response body.
#
# FastAPI also stamps the response with the header
# `Content-Type: application/json` so whatever is receiving it (a
# browser, another program, /docs's Try-it-out panel) knows how to
# interpret the text — that is the "Media type: application/json"
# line you see against every Response in /docs.
#
# The symmetry matters: you write Python, and JSON is handled at the
# boundary in BOTH directions, automatically. Every `return` below
# works the same way. The list returned by GET /items goes through
# the same conversion — a Python list of Pydantic `Item` objects on
# the way in, a JSON array of `{"name": ..., "price": ...}` objects
# on the way out.


@app.post("/items")  # CREATE
def create_item(item: Item):
    items.append(item)
    return {"created": item, "total": len(items)}


@app.get("/items")  # READ
def read_items():
    return items


# A note on the `{i}` you are about to see in the next two URL patterns.
#
# CREATE (POST /items) adds a NEW item to the list — there is no
# existing item to point at, so the URL is just `/items`. READ
# (GET /items) returns the WHOLE list — also no specific item to
# point at. But UPDATE and DELETE both act on ONE SPECIFIC item that
# already exists in the list. You cannot say "update an item" without
# also saying WHICH item. So the URL itself has to carry that
# information.
#
# The shape `/items/{i}` is FastAPI's syntax for a URL with a
# placeholder. The `{i}` in the path pattern matches the same `i`
# parameter in the function signature below. So:
#
#     PUT /items/0   -> calls update_item(i=0, item=...)
#     PUT /items/3   -> calls update_item(i=3, item=...)
#
# FastAPI also notices that the function signature says `i: int` —
# meaning `i` should be an integer — and automatically converts the
# string "3" from the URL into the integer 3 before calling your
# function. Send `PUT /items/abc` and FastAPI rejects it with the
# same kind of 422 you saw earlier; the boundary is doing its job
# again, this time on URL data instead of body data.
#
# In this primer, `i` is just a position in a Python list (0, 1, 2,
# ...). In a real database-backed app — like the one the course
# builds from Module 5 onwards — `i` usually becomes the row's
# primary key, the database's permanent ID for that specific
# record. Same idea, different storage.

@app.put("/items/{i}")  # UPDATE
def update_item(i: int, item: Item):
    items[i] = item
    return {"updated": item, "index": i}


@app.delete("/items/{i}")  # DELETE
def delete_item(i: int):
    return {"deleted": items.pop(i)}


# ── Two roles, one app ────────────────────────────────────────────────
# Up to now we have described how your app RECEIVES requests. To the
# browser sending those requests, your app is a SERVER — something that
# waits for HTTP requests to arrive, and sends back responses.
#
# But here is the thing about real applications: a server-app often
# needs to fetch its own information from somewhere else. When you visit
# a weather page, the weather server has to ask some other service
# "what's the temperature in Singapore right now?" In that moment, the
# weather server stops being only a server — it becomes a CLIENT of
# another service.
#
# That is exactly what happens in this course. The same FastAPI app you
# are building will play both roles at the same time:
#
#   - SERVER role: to the user's browser (everything shown above).
#   - CLIENT role: to Ollama, the local LLM running on
#                  http://localhost:11434, which the app will call to
#                  get an AI-generated answer (Module 3); and to a
#                  Postgres database on localhost:5432, where the app
#                  will save each question and answer (Module 5).
#
# One more word worth knowing: "localhost". `localhost` is the name
# your computer uses to refer to ITSELF. When code on your laptop talks
# to http://localhost:11434, the network traffic never actually leaves
# your laptop — it just bounces from one program (your FastAPI app on
# port 8000) to another program (Ollama on port 11434) running on the
# same machine, each listening at its own door number. 11434 is
# Ollama's standard port; 5432 is Postgres's standard port; 8000 is
# where uvicorn is running your FastAPI app. Three programs, one
# laptop, talking to each other over a network connection that never
# leaves the building.
#
# It is the same HTTP, the same code base, just different directions of
# travel. Knowing that one app can be both a server AND a client is the
# mental shift that unlocks the rest of the course.
# ──────────────────────────────────────────────────────────────────────
