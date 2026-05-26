interface PanelLabelProps {
  type: 'vulnerable' | 'secured';
  icon: string;
  title: string;
  description: string;
}

export default function PanelLabel({ type, icon, title, description }: PanelLabelProps) {
  return (
    <div className={`panel-label ${type}-label`}>
      <span className="label-icon">{icon}</span>
      <span className="label-text">{title}</span>
      <span className="label-description">{description}</span>
    </div>
  );
}
