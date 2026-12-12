local function color_row(row, row_number)
  local color = row_number % 2 == 1 and "white" or "tableStripe"
  for _, cell in ipairs(row.cells) do
    local first_block = cell.contents[1]
    if not first_block or (first_block.t ~= "Para" and first_block.t ~= "Plain") then
      first_block = pandoc.Plain({})
      cell.contents:insert(1, first_block)
    end
    first_block.content:insert(1, pandoc.RawInline("latex", "\\cellcolor{" .. color .. "}"))
  end
end

function Table(table_block)
  if not FORMAT:match("latex") then
    return nil
  end

  local row_number = 0
  for _, body in ipairs(table_block.bodies) do
    for _, row in ipairs(body.body) do
      row_number = row_number + 1
      color_row(row, row_number)
    end
  end

  if table_block.foot then
    for _, row in ipairs(table_block.foot.rows) do
      row_number = row_number + 1
      color_row(row, row_number)
    end
  end

  return table_block
end
