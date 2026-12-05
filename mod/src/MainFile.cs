using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using Godot;
using MegaCrit.Sts2.Core.Localization.Fonts;
using MegaCrit.Sts2.Core.Modding;
using SmartFormat.Utilities;

namespace UkrainianLocalization;

/// <summary>
/// The Ukrainian texts replace the English tables, so the game formats them with the "en" culture.
/// SmartFormat's English plural rule maps three forms to 0 | 1 | other, which gives "1 картки", "2 карток".
/// Three-form plurals ({X:plural:картка|картки|карток}) get the Ukrainian rule (1 | 2-4 | 5+);
/// two- and four-form plurals keep the English behaviour they were written for.
///
/// The English fonts (Kreon etc.) have no Cyrillic, so Godot looked up a system fallback font and
/// rasterized every glyph through it, which stutters on Steam Deck (Proton). We register Arvo 2.001
/// (Anton Koovit, SIL OFL 1.1, unmodified files embedded in this DLL) as the game's locale font substitute
/// for "eng", the same way the game substitutes Fira Sans for Russian and Polish.
/// </summary>
[ModInitializer("Initialize")]
public static class MainFile
{
    public const string ModId = "UkrainianLocalization";
    private const string Lang = "eng";

    public static void Initialize()
    {
        PluralRules.IsoLangToDelegate["en"] = Rule;
        try
        {
            RegisterFonts();
        }
        catch (Exception e)
        {
            GD.PrintErr($"[{ModId}] font substitution failed, keeping the game fonts: {e}");
        }
    }

    private static void RegisterFonts()
    {
        const BindingFlags flags = BindingFlags.NonPublic | BindingFlags.Static;
        var sets = (Dictionary<string, FontPathSet>)typeof(FontManager)
            .GetField("_languageFontPathSets", flags)!.GetValue(null)!;
        var cache = (Dictionary<string, Dictionary<FontType, Font>>)typeof(FontManager)
            .GetField("_localeFonts", flags)!.GetValue(null)!;

        // Fonts go straight into FontManager's cache; the path set only marks "eng" as substituted.
        cache[Lang] = new Dictionary<FontType, Font>
        {
            [FontType.Regular] = Load("Arvo-Regular.ttf"),
            [FontType.Bold] = Load("Arvo-Bold.ttf"),
            [FontType.Italic] = Load("Arvo-Italic.ttf"),
        };
        sets[Lang] = new CachedOnlyPathSet();
    }

    private static FontFile? _template;

    private static Font Load(string file)
    {
        using Stream s = typeof(MainFile).Assembly.GetManifestResourceStream($"{ModId}.fonts.{file}")
            ?? throw new FileNotFoundException(file);
        var bytes = new byte[s.Length];
        s.ReadExactly(bytes);
        var font = new FontFile { Data = bytes };

        // Render like the game's own English font (same import settings as Kreon).
        _template ??= ResourceLoader.Load<FontFile>("res://fonts/kreon_regular.ttf");
        if (_template != null)
        {
            font.Antialiasing = _template.Antialiasing;
            font.Hinting = _template.Hinting;
            font.SubpixelPositioning = _template.SubpixelPositioning;
            font.MultichannelSignedDistanceField = _template.MultichannelSignedDistanceField;
            font.MsdfPixelRange = _template.MsdfPixelRange;
            font.MsdfSize = _template.MsdfSize;
            font.GenerateMipmaps = _template.GenerateMipmaps;
            font.ForceAutohinter = _template.ForceAutohinter;
            font.Oversampling = _template.Oversampling;
            font.KeepRoundingRemainders = _template.KeepRoundingRemainders;
        }
        return font;
    }

    /// <summary>No resource paths: the fonts are pre-filled in FontManager's cache.</summary>
    private sealed class CachedOnlyPathSet : FontPathSet
    {
        public override string? GetPath(FontType type) => null;
    }

    private static int Rule(decimal value, int count) => count switch
    {
        2 => value == 1m ? 0 : 1,
        3 => Ukrainian(value),
        4 => value < 0m ? 0 : value == 0m ? 1 : value == 1m ? 2 : 3,
        _ => -1,
    };

    private static int Ukrainian(decimal value)
    {
        if (value != decimal.Truncate(value)) return 1; // fractions: "2,5 картки"
        decimal n = decimal.Abs(value);
        decimal mod10 = n % 10m, mod100 = n % 100m;
        if (mod10 == 1m && mod100 != 11m) return 0;
        if (mod10 >= 2m && mod10 <= 4m && (mod100 < 12m || mod100 > 14m)) return 1;
        return 2;
    }
}
