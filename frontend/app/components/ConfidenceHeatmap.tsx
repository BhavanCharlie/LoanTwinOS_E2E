'use client';
import { ConfidenceHeatmapItem } from "../../lib/api";

interface ConfidenceHeatmapProps {
  items: ConfidenceHeatmapItem[];
  onItemClick?: (item: ConfidenceHeatmapItem) => void;
}

export default function ConfidenceHeatmap({ items, onItemClick }: ConfidenceHeatmapProps) {
  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.95) return 'success';
    if (confidence >= 0.90) return 'primary';
    if (confidence >= 0.85) return 'warning';
    return 'danger';
  };

  const getConfidenceLabel = (confidence: number) => {
    return Math.round(confidence * 100) + '%';
  };

  // Group by entity type
  const grouped = items.reduce((acc, item) => {
    if (!acc[item.entity_type]) {
      acc[item.entity_type] = [];
    }
    acc[item.entity_type].push(item);
    return acc;
  }, {} as Record<string, ConfidenceHeatmapItem[]>);

  return (
    <div className="card">
      <div className="h2 mb-md">Confidence Heatmap</div>
      <div className="small mb-md" style={{ opacity: 0.7 }}>
        Items requiring review are highlighted. Click to verify.
      </div>
      
      {Object.entries(grouped).map(([entityType, typeItems]) => (
        <div key={entityType} className="mb-md">
          <div className="h3 mb-sm" style={{ fontSize: 14, fontWeight: 600 }}>
            {entityType} ({typeItems.length})
          </div>
          <div className="flex flex-wrap gap-sm">
            {typeItems.map((item) => {
              const color = getConfidenceColor(item.confidence);
              const needsReview = item.needs_review;
              
              return (
                <div
                  key={`${item.entity_type}-${item.entity_id}`}
                  className={`tag ${color}`}
                  style={{
                    cursor: onItemClick ? 'pointer' : 'default',
                    border: needsReview ? '2px solid var(--accent-warning)' : 'none',
                    fontWeight: needsReview ? 700 : 400,
                    position: 'relative'
                  }}
                  onClick={() => onItemClick?.(item)}
                  title={`${item.entity_name} - ${getConfidenceLabel(item.confidence)} confidence${needsReview ? ' - Needs Review' : ''}`}
                >
                  {item.entity_name.length > 30 
                    ? item.entity_name.substring(0, 30) + '...' 
                    : item.entity_name}
                  <span style={{ marginLeft: 6, opacity: 0.8 }}>
                    {getConfidenceLabel(item.confidence)}
                  </span>
                  {needsReview && (
                    <span style={{ marginLeft: 4, fontSize: 10 }}>⚠</span>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      ))}
      
      {items.length === 0 && (
        <div className="empty-state">No items to display</div>
      )}
    </div>
  );
}


