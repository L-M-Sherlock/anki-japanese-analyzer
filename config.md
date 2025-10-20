## Configuration Options

### `max_deinflect_depth` (default: `10`)
- **Type**: Integer
- **Description**: Maximum depth for recursive deinflection
- **Range**: 1-20
- **Example**: `10`

Higher values allow more complex transformation chains but may slow down analysis.

### `max_results_display` (default: `20`)
- **Type**: Integer
- **Description**: Maximum number of results to show in dialogs
- **Range**: 1-100
- **Example**: `20`

Limits the number of analysis results displayed to avoid overwhelming the user.

### `max_transforms_per_result` (default: `5`)
- **Type**: Integer
- **Description**: Maximum number of transformations to show per result
- **Range**: 1-20
- **Example**: `5`

Controls how many transformation chains are displayed for each result.

### `show_conditions` (default: `false`)
- **Type**: Boolean
- **Description**: Whether to show grammatical conditions in results
- **Example**: `true` or `false`

When enabled, shows verb types and conditions (e.g., "v5", "v1") in the analysis.

### `target_field` (default: `"Sentence"`)
- **Type**: String
- **Description**: The field name to analyze in your cards
- **Example**: `"Sentence"`, `"Expression"`, `"Japanese"`

**Important**: Only this field will be analyzed. Change this to match your deck structure.

### `extract_tags` (default: `["b"]`)
- **Type**: Array of strings or single string
- **Description**: Ordered list of HTML tags whose contents should be extracted and analyzed
- **Example**: `["b"]`, `["ruby", "b"]`, `"span"`

The analyzer tries each tag in order and extracts the first matching tag's inner text. If no tags match or the list is empty, the entire field (after stripping HTML) is analyzed.

**Example**:
```html
（西片）<br>つい<b>投げちゃった</b>けど<br>まさか入るなんて
```
With the default `["b"]`, only `投げちゃった` is analyzed.

### `expression_field` (default: `"Expression"`)
- **Type**: String
- **Description**: Field containing the dictionary-form expression used to prioritize matches
- **Example**: `"Expression"`, `"Vocabulary"`

When provided and present on the note, transformations are filtered to emphasize the matching base form.

### `min_text_length` (default: `1`)
- **Type**: Integer
- **Description**: Minimum length of text to analyze
- **Range**: 1-10
- **Example**: `1`

Text shorter than this length will be ignored during analysis.

### `show_browser_context_menu` (default: `true`)
- **Type**: Boolean
- **Description**: Whether to show the analyzer in browser context menu
- **Example**: `true` or `false`

When enabled, adds "Analyze Japanese Cards" to the browser's right-click menu.

### `show_reviewer_context_menu` (default: `true`)
- **Type**: Boolean
- **Description**: Whether to show the analyzer in reviewer context menu
- **Example**: `true` or `false`

When enabled, adds "Analyze Current Card" to the reviewer's right-click menu.