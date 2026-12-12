function Meta(meta)
  if not FORMAT:match("latex") then
    return nil
  end

  if not quarto.project.offset then
    error("Quarto プロジェクトへの相対パスを取得できません")
  end

  local font_dir = pandoc.path.join({
    quarto.project.offset, "fonts", "UDEVGothic_HS_v2.2.0"
  })
  font_dir = font_dir:gsub("\\", "/") .. "/"

  local header = [[
\setCJKmainfont[Path=\detokenize{]] .. font_dir .. [[},Extension=.ttf,BoldFont=UDEVGothic35HSJPDOC-Bold]{UDEVGothic35HSJPDOC-Regular}
\setCJKmonofont[Path=\detokenize{]] .. font_dir .. [[},Extension=.ttf,BoldFont=UDEVGothicHS-Bold]{UDEVGothicHS-Regular}
\setmainfont[Path=\detokenize{]] .. font_dir .. [[},Extension=.ttf,BoldFont=UDEVGothic35HSJPDOC-Bold]{UDEVGothic35HSJPDOC-Regular}
\setmonofont[Path=\detokenize{]] .. font_dir .. [[},Extension=.ttf,BoldFont=UDEVGothicHS-Bold]{UDEVGothicHS-Regular}
]]
  meta["header-includes"] = meta["header-includes"] or pandoc.MetaList({})
  meta["header-includes"]:insert(pandoc.MetaBlocks({pandoc.RawBlock("latex", header)}))
  return meta
end
