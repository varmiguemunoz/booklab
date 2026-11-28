import type { IconType } from "react-icons";

type Props = { icon: IconType; label: string; onClick: () => void; disabled?: boolean };

export function IconButton({ icon: Icon, label, onClick, disabled }: Props) {
  return (
    <button
      type="button"
      className="icon-button"
      aria-label={label}
      title={label}
      onClick={onClick}
      disabled={disabled}
    >
      <Icon aria-hidden="true" />
    </button>
  );
}
