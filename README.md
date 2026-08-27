# UhPM Tool
- CLI tool: paste a YouTube link >> get its filler-word density ['Uh' count per minute"].
- acceptable: <2 | critical: 2-4 | handicapped: 4<

## Run
1. (Install UV): 
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
2. Download to current folder:
```bash
git clone https://github.com/load-k/uh_score.git && cd uh_score
```
3. Run:
```bash
uv run uh.py
```