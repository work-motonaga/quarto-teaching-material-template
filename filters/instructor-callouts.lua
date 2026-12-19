-- 指導員向けのコールアウトを使用することで、
-- PDF 出力したときに受講者向けの PDF には表示されない補足情報を記述することができます。

-- callout (コールアウト) とは、特定の注意点や補足情報を強調して表示するためのブロックです。
-- 通常、コールアウトは `::: {.callout-note} ... 内容 ...  :::` のように記述します。
-- 指導員向けのコールアウトは、
-- `::: {.callout-note .inst title="指導員向けの補足"} ... 内容 ... :::` のように記述します。

local callout_classes = {
  callout = true,
  ["callout-note"] = true,
  ["callout-tip"] = true,
  ["callout-warning"] = true,
  ["callout-caution"] = true,
  ["callout-important"] = true,
}

function Pandoc(doc)
  if doc.meta["show-instructor-callouts"] == true then
    return nil
  end

  return doc:walk({
    Div = function(div)
      if not div.classes:includes("inst") then
        return nil
      end

      for _, class in ipairs(div.classes) do
        if callout_classes[class] then
          return {}
        end
      end
    end
  })
end
