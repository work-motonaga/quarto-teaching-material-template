local function is_default_rule_or_table_end(line)
  return line:match([[^%s*\toprule]]) or
      line:match([[^%s*\midrule]]) or
      line:match([[^%s*\bottomrule]]) or
      line:match([[^%s*\cmidrule]]) or
      line:match([[^%s*\hline]]) or
      line:match([[^%s*\end]])
end

local function is_table_environment(environment)
  return environment == "tabular" or environment == "tabular*" or
      environment == "longtable" or environment == "longtable*"
end

local function update_environments(line, environments, row_environment_depth)
  local position = 1
  while true do
    local begin_position = line:find("\\begin%s*{", position)
    local end_position = line:find("\\end%s*{", position)
    local command_position
    local is_begin
    if begin_position and (not end_position or begin_position < end_position) then
      command_position = begin_position
      is_begin = true
    elseif end_position then
      command_position = end_position
      is_begin = false
    else
      break
    end

    local name_start = line:find("{", command_position, true) + 1
    local name_end = line:find("}", name_start, true)
    local environment = line:sub(name_start, name_end - 1)
    if is_begin then
      environments[#environments + 1] = environment
      if not row_environment_depth and is_table_environment(environment) then
        row_environment_depth = #environments
      end
    elseif environments[#environments] == environment then
      environments[#environments] = nil
    end
    position = name_end + 1
  end
  return row_environment_depth
end

function Table(table_block)
  if not FORMAT:match("latex") then
    return nil
  end

  local latex = pandoc.write(pandoc.Pandoc({table_block}), "latex")
  local lines = {}
  for line in (latex .. "\n"):gmatch("(.-)\n") do
    lines[#lines + 1] = line
  end

  local output = {}
  local environments = {}
  local row_environment_depth
  for index, line in ipairs(lines) do
    row_environment_depth = update_environments(
      line, environments, row_environment_depth)
    output[#output + 1] = line
    if row_environment_depth and #environments == row_environment_depth and
        line:match([[\\%s*$]]) then
      local next_line = ""
      for next_index = index + 1, #lines do
        if not lines[next_index]:match("^%s*$") then
          next_line = lines[next_index]
          break
        end
      end
      if not is_default_rule_or_table_end(next_line) then
        output[#output + 1] = [[\hline]]
      end
    end
  end

  return pandoc.RawBlock("latex", table.concat(output, "\n"))
end
