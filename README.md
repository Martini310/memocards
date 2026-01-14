# Memocards

A flashcard learning application with spaced repetition, built with FastAPI backend and Next.js frontend.

## Recent changes
- Added refresh token support (server-side hashed tokens with rotation and revocation).
- Security hardening: enforced `JWT_SECRET` in non-dev environments, tightened CORS defaults.
- Consolidated code under `app/` and removed legacy duplicate modules.
- Added unit tests for auth services and token flows.
- **Added CSV import/export functionality for decks with security validation.**

## CSV Import/Export

### Importing Decks from CSV

You can import decks from CSV files to quickly create decks with multiple flashcards.

#### CSV File Format

The CSV file must follow this format:

1. **Required columns**: `front` and `back`
2. **Optional columns**: `image_url`, `audio_url`, `context`, `hint`, `example`, `notes`, `tags`, and any custom metadata fields
3. **Encoding**: UTF-8
4. **Delimiter**: Comma (`,`)
5. **Header row**: Must include column names

#### Example CSV Files

**Basic format (minimal):**
```csv
front,back
Hello,Hello
World,Świat
Thank you,Dziękuję
Good morning,Dzień dobry
```

**Extended format with optional fields:**
```csv
front,back,image_url,audio_url,context,hint,example,notes,tags
Hello,Hello,https://example.com/images/hello.jpg,https://example.com/audio/hello.mp3,"Greeting someone","Use when meeting","Hello, how are you?","Common greeting",greeting,basic
World,Świat,https://example.com/images/world.jpg,,,"The planet we live on","Think of Earth","The world is beautiful",,vocabulary
Thank you,Dziękuję,,https://example.com/audio/dziekuje.mp3,"Expressing gratitude","Polite response","Thank you for your help","Very common phrase",polite,essential
Good morning,Dzień dobry,,,,Morning greeting,"Use before noon","Good morning, teacher!",,greeting,time
```

**Format for different deck types:**

**Language Learning:**
```csv
front,back,context,example,audio_url
Bonjour,Hello,"Greeting someone","Bonjour, comment allez-vous?",https://example.com/bonjour.mp3
Merci,Thank you,"Expressing gratitude","Merci beaucoup!",https://example.com/merci.mp3
```

**Definition/Concept:**
```csv
front,back,context,example,notes
Photosynthesis,Process by which plants convert light into energy,"Biology concept","Plants use photosynthesis to grow","Key concept in biology"
Mitochondria,Powerhouse of the cell,"Cell biology","Mitochondria produce ATP","Important for energy production"
```

**Question-Answer:**
```csv
front,back,context,hint
What is the capital of France?,Paris,"Geography question","Think of the Eiffel Tower"
Who wrote Romeo and Juliet?,William Shakespeare,"Literature question","English playwright"
```

**Quiz:**
```csv
front,back,context,notes
What is 2+2?,4,"Basic math","Simple addition"
What is the speed of light?,299792458 m/s,"Physics constant","Approximate value"
```

#### CSV Format Rules

- **File size limit**: Maximum 10MB
- **Row limit**: Maximum 10,000 rows
- **Field length**: Maximum 5,000 characters per field (URLs: 500 characters max)
- **Encoding**: Must be UTF-8
- **Required columns**: `front` and `back` (case-sensitive)
- **Optional columns**: All other columns are optional and can be included as needed
- **Empty rows**: Will be skipped
- **Special characters**: Allowed, but dangerous formula characters (`=`, `+`, `-`, `@`) are automatically sanitized to prevent CSV injection attacks

#### Field Descriptions

- **`front`** (required): The front side of the flashcard
- **`back`** (required): The back side of the flashcard
- **`image_url`** (optional): URL or path to an image for the card (max 500 chars)
- **`audio_url`** (optional): URL or path to an audio file for pronunciation (max 500 chars)
- **`context`** (optional): Additional context or explanation for the card
- **`hint`** (optional): A hint to help remember the answer
- **`example`** (optional): Example usage or sentence
- **`notes`** (optional): Additional notes or comments
- **`tags`** (optional): Comma-separated tags for categorization (e.g., "vocabulary,basic,greeting")
- **Custom fields**: Any other column names will be stored in the card's metadata and can be used for deck-specific purposes

#### Import Process

1. Go to Dashboard
2. Click "Import" button
3. Select a CSV file
4. Enter deck title (required)
5. Optionally add description
6. Choose visibility:
   - **Private** (default): Only visible to you
   - **Public**: Can be discovered and copied by other users
   - **Official** (admin only): Available to all users as an official deck

#### Security Features

The import process includes multiple security validations:

- **CSV Injection Prevention**: Automatically sanitizes dangerous formula characters
- **File Size Validation**: Prevents oversized files
- **Content Validation**: Checks for malicious patterns
- **Encoding Validation**: Ensures proper UTF-8 encoding
- **Row/Field Limits**: Prevents resource exhaustion

### Exporting Decks to CSV

You can export any deck you have access to (your own decks, public decks, or official decks) to a CSV file.

#### Export Process

1. Open the deck you want to export
2. Click the "Export" button
3. The CSV file will be downloaded automatically

#### Exported CSV Format

The exported CSV file will include:
- Header row with all available columns (`front`, `back`, and any optional fields that have values)
- One row per flashcard
- UTF-8 encoding
- Proper escaping of special characters
- All optional fields that have values (image_url, audio_url, context, hint, example, notes, tags, and custom metadata)

#### Example Exported CSV

If your deck has cards with various fields, the export will include all columns that have at least one value:

```csv
front,back,image_url,context,example,tags
Hello,Hello,https://example.com/hello.jpg,"Greeting","Hello, how are you?",greeting,basic
World,Świat,,"The planet","The world is beautiful",vocabulary
Thank you,Dziękuję,,,"Expressing gratitude","Thank you!",polite
```

Cards without values for optional fields will have empty cells in those columns.

### Tips

- **Large decks**: For decks with many cards, consider splitting into multiple smaller CSV files
- **Special characters**: Unicode characters (emojis, accented letters, etc.) are fully supported
- **Line breaks**: Line breaks within fields are preserved
- **Commas in content**: Commas within field content are automatically handled by CSV escaping
- **Excel compatibility**: Exported files are compatible with Excel, Google Sheets, and other spreadsheet applications
