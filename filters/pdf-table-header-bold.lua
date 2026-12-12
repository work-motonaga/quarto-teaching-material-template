local function bold_header_cell(cell)
  for _, block in ipairs(cell.contents) do
    if block.t == "Para" or block.t == "Plain" then
      block.content = pandoc.Strong(block.content)
    end
  end
end

function Table(table_block)
  if not FORMAT:match("latex") then
    return nil
  end

  if table_block.head and table_block.head.rows then
    for _, row in ipairs(table_block.head.rows) do
      for _, cell in ipairs(row.cells) do
        bold_header_cell(cell)
      end
    end
  end

  return table_block
end
