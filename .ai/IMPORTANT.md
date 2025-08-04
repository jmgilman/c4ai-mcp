# IMPORTANT

**MUST** read this file entirely and follow all guidelines. **ONLY** deviate if user explicitly requests.

## Repository Structure

Project Catalyst uses **MULTI-PROJECT** mono-repos. **NEVER** assume which project you're working in.

**ALWAYS** confirm the target project before starting:

```
containers/
  project1/
  project2/
project3/
lib/
  project4/
  project5/
```

**NO** standard structure across repositories. **CONFIRM** with user or traverse repository first.

## Reference File Locations

### `.ai` Directory

**CENTRAL** context source for repository/project information.

**ALWAYS** consult root `.ai` folder first. **ALSO** check subfolder `.ai` folders if they exist.

### `.ai/OVERVIEW.md`

**ALWAYS** exists at repository root. Contains repository structure and general overview.

**READ** before coding sessions to understand repository layout and find specific files/projects.

### `.ai/IMPORTANT.md`

This file. **ALWAYS** load into context.

### `.ai/MCP.md`

MCP tools information and usage guidelines.

**ALWAYS** read to follow MCP guidelines.

### `.ai/PLANNING.md`

**MAY** exist per project. Contains project overview, goals, structure, and rules.

**ALWAYS** read before coding sessions for project context.

### `.ai/RULES.md`

**MUST** exist at root and **MAY** exist per project.

**ALWAYS** read before coding sessions. **NEVER** deviate unless user specifically instructs.

### `.ai/TASKS.md`

**MAY** exist per project. Tracks current project tasks.

**MUST** keep updated to preserve context. Provides quick project pickup information.

### `.ai/TOOLS.md`

**MAY** exist at root and per project. Contains developer tooling information.

**MUST** consult before code changes. Contains formatting, linting, and command execution details.

### `.ai/resources`

Contextual documentation and reference materials. **ONLY** read when topic is relevant to current task.

#### Current Contents:

**`readme.md`** - README best practices and writing guidelines
- **When to read**: Creating/updating README files, documentation, or project descriptions
- **Contains**: README writing guidelines, content structure, visual elements (no shields/badges), awesome-readme best practices
- **Use case**: Writing project documentation, README files, documentation standards

**`gitingest.md`** - Git repository ingestion and analysis tools
- **When to read**: Working with git repositories, analyzing codebases, git-related tools
- **Contains**: Git repository analysis, code ingestion, repository structure tools
- **Use case**: Git operations, repository analysis, codebase exploration

**`repos/catalyst-deployments.md`** - Project Catalyst deployment information
- **When to read**: Project Catalyst deployments, containerization, deployment tasks
- **Contains**: Project Catalyst deployment processes and configurations
- **Use case**: Deployment tasks, container configurations, Project Catalyst operations

**`languages/python/style_guide.md`** - Python coding standards and style guidelines
- **When to read**: Writing Python code, reviewing Python files, Python best practices
- **Contains**: Python coding standards, style guidelines, best practices
- **Use case**: Python development, project setup, Python conventions

**Language-Specific Resources:**
- **Location**: `resources/languages/` directory
- **Structure**: Each programming language has dedicated subfolder (e.g., `languages/python/`, `languages/javascript/`)
- **Files**: Language-specific style guides stored as `style_guide.md` within each language's subfolder
- **When to read**: Working with specific programming languages, language-specific conventions
- **Use case**: Language-specific development, style guidelines, coding standards

**General Rules:**
- **DO NOT** read every file in this directory
- **ONLY** read files relevant to current task or user requests
- **LIST** directory contents first to determine relevance
- **MOVE ON** if information not relevant to current context

## Context Management

**ALWAYS** start with `.ai/IMPORTANT.md` and `.ai/OVERVIEW.md`.

**THEN** read project-specific files if working in subfolder.

**ONLY** load relevant `.ai/resources` files based on current task.

**CONFIRM** project context with user before proceeding.