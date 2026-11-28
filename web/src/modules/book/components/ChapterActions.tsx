import { LuPause, LuPlay, LuRotateCw, LuX } from "react-icons/lu";
import { IconButton } from "../../core/components/IconButton";
import type { useQueueControl } from "../hooks/useProcessing";
import type { Phase } from "../types";

type Props = { n: number; phase?: Phase; queue: ReturnType<typeof useQueueControl> };

const REGENERATE_QUESTION =
  "¿Regenerar este capítulo? Se borrará la versión actual y volverá a procesarse.";

export function ChapterActions({ n, phase, queue }: Props) {
  const remove = (label: string) => (
    <IconButton icon={LuX} label={label} onClick={() => queue.remove(n)} />
  );

  if (phase === "queued") {
    return (
      <>
        <IconButton icon={LuPause} label="Pausar" onClick={() => queue.pause(n)} />
        {remove("Quitar de la cola")}
      </>
    );
  }
  if (phase === "running") {
    return (
      <>
        <IconButton
          icon={LuPause}
          label="Pausar al terminar la sección en curso"
          onClick={() => queue.pause(n)}
        />
        {remove("Detener y quitar de la cola")}
      </>
    );
  }
  if (phase === "paused") {
    return (
      <>
        <IconButton icon={LuPlay} label="Reanudar" onClick={() => queue.resume(n)} />
        {remove("Quitar de la cola")}
      </>
    );
  }
  if (phase === "done") {
    const regenerate = () => window.confirm(REGENERATE_QUESTION) && queue.regenerate(n);
    return <IconButton icon={LuRotateCw} label="Regenerar capítulo" onClick={regenerate} />;
  }
  return null;
}
