# Penny, the pennyWise panda (Rive)

`assets/rive/penny.riv` is built from the files here with the
[Rive CLI](https://rive.app/cli).

| Path | What it is |
|---|---|
| `art/penny.svg` | Standing Penny (arms down) in the app's teal palette: the mascot's body and face |
| `art/panda.svg` | The older panda with raised thumbs-up arms; only its arms are used, recoloured |
| `tool/penny_art.py` | Turns `penny.svg` into Rive shapes and splits its body outline into a torso and two arms |
| `tool/panda.py` | Turns `panda.svg` into Rive shapes; supplies the thumbs-up arms |
| `tool/gen_penny.py` | Writes `penny/scene.rml`: the artboard, the animations, the state machine and the view model |
| `penny/` | The Rive project (`rive.yaml` + generated `scene.rml`) |

## The file's contract

Artboard **Penny** (400 x 400, transparent), state machine **Mascot**,
view model **Mascot**:

| Property | Type | Meaning |
|---|---|---|
| `mood` | number | 0 idle, 1 wave, 2 happy, 3 celebrate, 4 worried, 5 thinking, 6 sleeping, 7 thumbsUp |
| `tap` | trigger | A short giggle. Tapping Penny fires it too |

`PandaMood` in `lib/core/widgets/panda_mascot.dart` uses the same order.

Penny stands with her arms down. The thumbs-up arms appear only in
**celebrate** (both paws) and **thumbsUp** (one paw, the other resting);
`THUMB_*` in `gen_penny.py` fits them so their base tucks under the torso.

## Rebuild

```bash
python3 -I rive/tool/gen_penny.py
rive rive/penny --verify
rive inspect rive/penny --summary        # "problems" should be []
rive rive/penny --screenshot=/tmp/penny.png --data=mood=3 --advance=30
rive rive/penny --publish --output-dir=../../assets/rive   # needs `rive login`
```

`--publish` needs a Rive account. On the Free plan the published file carries
the Rive splash watermark; a paid plan removes it.
