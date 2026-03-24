interface ImportUrlCardProps {
  projectId: string
  douyinUrl: string
  onProjectIdChange: (value: string) => void
  onDouyinUrlChange: (value: string) => void
  onImportDouyinUrl: () => void
}

export function ImportUrlCard({
  projectId,
  douyinUrl,
  onProjectIdChange,
  onDouyinUrlChange,
  onImportDouyinUrl,
}: ImportUrlCardProps) {
  return (
    <section>
      <h2>Import URL</h2>
      <label>
        Project ID
        <input value={projectId} onChange={(event) => onProjectIdChange(event.target.value)} />
      </label>
      <label>
        Douyin URL
        <input value={douyinUrl} onChange={(event) => onDouyinUrlChange(event.target.value)} />
      </label>
      <button type="button" onClick={onImportDouyinUrl}>
        Import Douyin URL
      </button>
    </section>
  )
}
