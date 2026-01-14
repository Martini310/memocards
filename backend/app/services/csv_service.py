"""
CSV import/export service with security validation
Prevents CSV injection attacks and validates data
"""
import csv
import io
import re
from typing import List, Dict, Any, Tuple, Optional
from fastapi import HTTPException, status


# CSV injection prevention - dangerous characters that could execute formulas
DANGEROUS_START_CHARS = ['=', '+', '-', '@', '\t', '\r']
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
MAX_ROWS = 10000
MAX_FIELD_LENGTH = 5000


def sanitize_csv_value(value: str) -> str:
    """
    Sanitize a CSV value to prevent injection attacks.
    Escapes dangerous starting characters.
    """
    if not value:
        return ""
    
    # Remove null bytes
    value = value.replace('\x00', '')
    
    # If value starts with dangerous character, prefix with single quote
    # This prevents Excel/CSV formula injection
    if value and value[0] in DANGEROUS_START_CHARS:
        value = "'" + value
    
    return value


def validate_csv_value(value: str, field_name: str, required: bool = False) -> Optional[str]:
    """
    Validate and sanitize a CSV field value.
    Raises HTTPException if validation fails.
    Returns None if value is empty and not required.
    """
    if not value or not value.strip():
        if required:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{field_name} is required but is empty"
            )
        return None
    
    if not isinstance(value, str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {field_name}: must be a string"
        )
    
    value = value.strip()
    
    if len(value) > MAX_FIELD_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} exceeds maximum length of {MAX_FIELD_LENGTH} characters"
        )
    
    # Check for suspicious patterns (basic check)
    # Look for potential script injection patterns
    suspicious_patterns = [
        r'<script[^>]*>',
        r'javascript:',
        r'on\w+\s*=',
    ]
    
    for pattern in suspicious_patterns:
        if re.search(pattern, value, re.IGNORECASE):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{field_name} contains potentially unsafe content"
            )
    
    return sanitize_csv_value(value)


def validate_url(value: str, field_name: str) -> Optional[str]:
    """
    Validate URL field (for image_url, audio_url).
    Returns None if empty, validated URL otherwise.
    """
    if not value or not value.strip():
        return None
    
    value = value.strip()
    
    # Basic URL validation
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    if not url_pattern.match(value) and not value.startswith('/'):
        # Allow relative paths starting with /
        if not value.startswith('/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{field_name} must be a valid URL or relative path"
            )
    
    if len(value) > 500:  # Match database field length
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} exceeds maximum length of 500 characters"
        )
    
    return sanitize_csv_value(value)


def parse_csv_file(file_content: bytes) -> List[Dict[str, str]]:
    """
    Parse CSV file content with validation.
    Returns list of dictionaries with card data.
    """
    # Check file size
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum of {MAX_FILE_SIZE / (1024*1024):.1f}MB"
        )
    
    try:
        # Try to decode as UTF-8
        text_content = file_content.decode('utf-8')
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be UTF-8 encoded"
        )
    
    # Parse CSV
    try:
        reader = csv.DictReader(io.StringIO(text_content))
        rows = list(reader)
    except csv.Error as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid CSV format: {str(e)}"
        )
    
    # Check row count
    if len(rows) > MAX_ROWS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File contains too many rows (max {MAX_ROWS})"
        )
    
    if len(rows) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CSV file is empty or has no data rows"
        )
    
    # Validate required columns
    required_columns = {'front', 'back'}
    if not rows:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CSV file has no data rows"
        )
    
    first_row_keys = set(rows[0].keys())
    missing_columns = required_columns - first_row_keys
    if missing_columns:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Missing required columns: {', '.join(missing_columns)}"
        )
    
    # Optional columns that can be included
    optional_columns = {'image_url', 'audio_url', 'context', 'hint', 'example', 'notes', 'tags'}
    
    # Validate and sanitize each row
    validated_rows = []
    for i, row in enumerate(rows, start=2):  # Start at 2 (row 1 is header)
        try:
            # Required fields
            front = validate_csv_value(row.get('front', ''), f"Row {i}, front", required=True)
            back = validate_csv_value(row.get('back', ''), f"Row {i}, back", required=True)
            
            if not front or not back:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Row {i}: front and back fields cannot be empty"
                )
            
            # Optional fields
            image_url = validate_url(row.get('image_url', ''), f"Row {i}, image_url")
            audio_url = validate_url(row.get('audio_url', ''), f"Row {i}, audio_url")
            context = validate_csv_value(row.get('context', ''), f"Row {i}, context")
            hint = validate_csv_value(row.get('hint', ''), f"Row {i}, hint")
            example = validate_csv_value(row.get('example', ''), f"Row {i}, example")
            notes = validate_csv_value(row.get('notes', ''), f"Row {i}, notes")
            tags = validate_csv_value(row.get('tags', ''), f"Row {i}, tags")
            
            # Build metadata dict from optional fields
            metadata = {}
            if context:
                metadata['context'] = context
            if hint:
                metadata['hint'] = hint
            if example:
                metadata['example'] = example
            if notes:
                metadata['notes'] = notes
            if tags:
                # Tags can be comma-separated
                metadata['tags'] = [tag.strip() for tag in tags.split(',') if tag.strip()]
            
            # Collect any other custom metadata fields (excluding known fields)
            known_fields = {'front', 'back', 'image_url', 'audio_url', 'context', 'hint', 'example', 'notes', 'tags'}
            for key, value in row.items():
                if key.lower() not in known_fields and value and value.strip():
                    # Store custom fields in metadata
                    validated_value = validate_csv_value(value, f"Row {i}, {key}")
                    if validated_value:
                        metadata[key.lower()] = validated_value
            
            card_data = {
                'front': front,
                'back': back,
            }
            
            if image_url:
                card_data['image_url'] = image_url
            if audio_url:
                card_data['audio_url'] = audio_url
            if metadata:
                card_data['metadata'] = metadata
            
            validated_rows.append(card_data)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error processing row {i}: {str(e)}"
            )
    
    return validated_rows


def generate_csv_export(cards: List[Dict[str, Any]]) -> bytes:
    """
    Generate CSV file content from card data.
    Returns bytes of CSV file.
    Includes all available fields: front, back, image_url, audio_url, context, and metadata.
    """
    output = io.StringIO()
    
    # Determine all possible fields from cards
    all_fields = {'front', 'back'}
    for card in cards:
        if card.get('image_path') or card.get('image_url'):
            all_fields.add('image_url')
        if card.get('audio_path') or card.get('audio_url'):
            all_fields.add('audio_url')
        
        # Check metadata for common fields
        metadata = card.get('extra_data', card.get('metadata', {}))
        if isinstance(metadata, dict):
            if metadata.get('context'):
                all_fields.add('context')
            if metadata.get('hint'):
                all_fields.add('hint')
            if metadata.get('example'):
                all_fields.add('example')
            if metadata.get('notes'):
                all_fields.add('notes')
            if metadata.get('tags'):
                all_fields.add('tags')
            
            # Add any other metadata fields
            for key in metadata.keys():
                if key not in {'context', 'hint', 'example', 'notes', 'tags'}:
                    all_fields.add(key.lower())
    
    # Standard field order
    standard_fields = ['front', 'back', 'image_url', 'audio_url', 'context', 'hint', 'example', 'notes', 'tags']
    fieldnames = []
    for field in standard_fields:
        if field in all_fields:
            fieldnames.append(field)
    
    # Add any other custom fields
    for field in sorted(all_fields):
        if field not in fieldnames:
            fieldnames.append(field)
    
    writer = csv.DictWriter(output, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
    writer.writeheader()
    
    # Write rows
    for card in cards:
        row_data = {}
        
        # Required fields
        front = card.get('front_content', card.get('front', ''))
        back = card.get('back_content', card.get('back', ''))
        row_data['front'] = sanitize_csv_value(str(front))
        row_data['back'] = sanitize_csv_value(str(back))
        
        # Optional media fields
        image_path = card.get('image_path') or card.get('image_url')
        if image_path:
            row_data['image_url'] = sanitize_csv_value(str(image_path))
        
        audio_path = card.get('audio_path') or card.get('audio_url')
        if audio_path:
            row_data['audio_url'] = sanitize_csv_value(str(audio_path))
        
        # Metadata fields
        metadata = card.get('extra_data', card.get('metadata', {}))
        if isinstance(metadata, dict):
            if 'context' in metadata and metadata['context']:
                row_data['context'] = sanitize_csv_value(str(metadata['context']))
            if 'hint' in metadata and metadata['hint']:
                row_data['hint'] = sanitize_csv_value(str(metadata['hint']))
            if 'example' in metadata and metadata['example']:
                row_data['example'] = sanitize_csv_value(str(metadata['example']))
            if 'notes' in metadata and metadata['notes']:
                row_data['notes'] = sanitize_csv_value(str(metadata['notes']))
            if 'tags' in metadata and metadata['tags']:
                tags = metadata['tags']
                if isinstance(tags, list):
                    tags_str = ', '.join(str(tag) for tag in tags)
                else:
                    tags_str = str(tags)
                row_data['tags'] = sanitize_csv_value(tags_str)
            
            # Add any other metadata fields
            for key, value in metadata.items():
                if key not in {'context', 'hint', 'example', 'notes', 'tags'} and value:
                    row_data[key.lower()] = sanitize_csv_value(str(value))
        
        writer.writerow(row_data)
    
    # Convert to bytes
    return output.getvalue().encode('utf-8')
