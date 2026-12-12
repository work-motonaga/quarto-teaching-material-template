function Code(code)
  if not FORMAT:match("latex") then
    return nil
  end

  return {
    pandoc.RawInline("latex", "\\colorbox{tableStripe}{"),
    code,
    pandoc.RawInline("latex", "}"),
  }
end
