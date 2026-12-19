# Profile catalog

The profile links to PROJECTS.md on the profile-catalog branch. The profile introduction and highlighted projects are curated. The directory and both technology indexes are generated together.

## Refresh

After the workflow lands on main, GitHub Actions checks for changes every six hours at minute 23 UTC. It can also run manually from main. A scheduled run may be delayed. Only the catalog file on profile-catalog is updated. The workflow uses the built-in token with repository contents write access. No personal token or access to private projects is needed.

For a local preview, run the following from the profile repository with Python 3.11+ and authenticated GitHub CLI. Use a clean checkout because preview generation writes PROJECTS.md locally.

~~~sh
python -B -m unittest discover -s tests
python -B scripts/catalog.py
~~~

The scheduled job uses the --publish option. The target file must already exist. A failed API request stops the run. Identical output creates no commit. Concurrent edits are protected by the existing file revision.

## Inclusion and exclusions

Only public, enabled, unarchived originals owned by m-ahmadK are eligible. The profile, SPM-TaskManager and known public team projects are excluded by name. Public metadata does not identify every collaborator. Add a shared, team-project or profile-exclude topic before making a new team repository public to exclude it from indexing. The generator never modifies a listed project.

GitHub language detection and repository topics supply the indexes. Add framework topics such as fastapi or flutter to describe tools that language detection cannot infer. Empty repositories may have no languages until GitHub processes the first push. Keep verified exceptions in scripts/catalog.py. Only link an actual public demo after verifying its destination.

NeuroLens and Formpilot have manually maintained descriptions. The job does not query their private contents. No model accuracy or clinical performance is implied.
