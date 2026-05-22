# FastAPI atomic primer

A single executable Python file that flashes the complete FastAPI mental model in about 55 lines — CRUD verbs, HTTP-method mapping, endpoints, Pydantic validation, server-vs-client duality. Used as the live opening demo before the 9-module *Local LLM Question Log* course.

## Run it

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

## The demo surface

Open **<http://localhost:8000/docs>**. The browser tab at `/` only shows `{"message": "hello api"}` and misses the point — `/docs` is the demo surface.

### What `/docs` is, and what it's called

The page that just opened is called **Swagger UI** — an interactive viewer for an **OpenAPI specification**. OpenAPI (previously known as "Swagger") is the industry-standard way of describing a web API in a single machine-readable document: every endpoint, every parameter, every response shape, every status code.

Here is the part that matters: **you did not write this page.** FastAPI generated the complete OpenAPI spec automatically by reading your route decorators, your Pydantic models, and your `i: int` type annotations. The raw spec lives at <http://localhost:8000/openapi.json>; Swagger UI is what FastAPI serves at `/docs` to make that JSON spec human-readable and clickable.

The header at the top of the page confirms this:

- **`FastAPI 0.1.0`** — your app's name and version (FastAPI's defaults; override them with `FastAPI(title=..., version=...)` if you want).
- **`OAS 3.1`** — the OpenAPI Specification version, 3.1. OAS is just the abbreviation for "OpenAPI Specification".
- **`/openapi.json`** — a link to the raw machine-readable spec, useful for tools that want to consume it programmatically (client-code generators, API gateways, contract testers).

### When you use it

Three audiences, same page:

1. **Building the API (you, the developer).** Every code change → refresh `/docs` → click "Try it out" to fire a real request against your running app. No curl, no Postman, no separate test client. The fastest possible developer feedback loop.
2. **Consuming the API (someone else's developer).** A teammate or external partner reads `/docs` to learn what your app exposes and how to call it — they never have to open your Python source.
3. **Documentation.** The page IS the documentation. Always up-to-date by construction, because it is generated from the running code. No drift between what the docs say and what the app actually does.

### How to read it, top to bottom

1. **The endpoint list.** Every route in your app, color-coded by HTTP verb (blue = GET, green = POST, orange = PUT, red = DELETE). In this primer: five rows — `GET /`, `POST /items`, `GET /items`, `PUT /items/{i}`, `DELETE /items/{i}`.
2. **Endpoint detail (expanded).** Click any row to open it. You see four sub-panels:
   - **Parameters** — what the endpoint reads from the URL. `PUT /items/{i}` lists `i` as an `integer (path)` parameter; `POST /items` shows *"No parameters"* because its data lives in the request body, not in the URL.
   - **Request body** (POST and PUT only) — the JSON shape the endpoint expects, with an editable example. `POST /items` shows `{"name": "string", "price": 0}` — that placeholder was generated from your `class Item(BaseModel)`.
   - **Responses** — every status code the endpoint can return, each with an example response body. Every endpoint lists `200 Successful Response`; POST / PUT / DELETE additionally list `422 Validation Error` (the same 422 explained in `main.py` — `{"detail": [{"loc": [...], "msg": "...", "type": "..."}]}` is the standard shape FastAPI uses to describe what was wrong with the input).
   - **Try it out.** The button that turns documentation into a live tester. Click it, edit the example values, click "Execute" — Swagger UI fires the actual HTTP request against your running app and shows you the actual response, status code, response headers, and the equivalent curl command if you ever need it.
3. **Schemas** — at the very bottom of the page. Every Pydantic model your app uses, listed as a reusable shape: `Item` (your custom one) plus FastAPI's built-in `HTTPValidationError` and `ValidationError` (the structures that make up a 422 response body). Click any of them to expand and see fields, types, and required-or-not flags.

### Walk through the five-step demo

With that vocabulary in place, run the demo:

1. **`POST /items`** with `{"name": "test", "price": 1.0}` → 200, the validated item echoed back.
2. **`POST /items`** with `{"name": "test", "price": "abc"}` → 422 validation error. Pydantic just caught the wrong type before any of your code ran. **This is the load-bearing demo beat.**
3. **`GET /items`** → returns the list of what you've POSTed.
4. **`PUT /items/0`** with new data → updates index 0.
5. **`DELETE /items/0`** → removes it. `GET /items` confirms.

## How this fits the course

The 9-module course builds the same skeleton with a real Ollama call, a real Postgres database, and the discipline to keep the code small. This primer is the *"see the whole shape first"*; the course is the *"build it slowly, properly, one fundamental at a time."*

## Notes

- This folder is intentionally outside the course master and cohort repos. It has its own `venv/`, its own `requirements.txt`, and shares no state with the course.
- Students do not clone this — it's an instructor live-demo asset. The `main.py` and the running `/docs` page are shown on screen during class opening.

## License

Released under the [PolyForm Noncommercial License 1.0.0](LICENSE). You may clone, fork, study, and modify this for personal learning and non-commercial teaching (free community workshops, internal corporate training). You may not use it as the curriculum for a fee-charging course. See [NOTICE.md](NOTICE.md) for plain-English allowed / not-allowed lists.
