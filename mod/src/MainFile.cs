using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using Godot;
using HarmonyLib;
using MegaCrit.Sts2.Core.Localization;
using MegaCrit.Sts2.Core.Localization.Fonts;
using MegaCrit.Sts2.Core.Modding;
using MegaCrit.Sts2.Core.Saves;
using SmartFormat.Utilities;

namespace UkrainianLocalization;

/// <summary>
/// Adds Ukrainian ("ukr", culture "uk") as its own language in the game's language list.
/// The game has no res://localization/ukr, so it lists the English tables and merges this mod's
/// res://UkrainianLocalization/localization/ukr/*.json over them; a missing key stays English.
///
/// The first launch with this version switches the game to Ukrainian once (a marker file in user://
/// remembers it); after that the player's choice in Settings is kept.
///
/// Plurals: three-form plurals ({X:plural:картка|картки|карток}) use the Ukrainian rule (1 | 2-4 | 5+);
/// two- and four-form plurals keep the English behaviour they were written for.
///
/// Fonts: the game's own fonts (Kreon etc.) have no Cyrillic, so Godot rasterized every glyph through a
/// system fallback font, which stutters on Steam Deck (Proton). Balsamiq Sans 1.020 (Michael Angeles,
/// The Balsamiq Sans Project Authors, SIL OFL 1.1; subset and decomposed by tools/make_fonts.py, embedded
/// in this DLL) is registered as the font substitute for "ukr", the same way the game substitutes
/// Fira Sans for Russian and Polish.
/// </summary>
[ModInitializer("Initialize")]
public static class MainFile
{
    public const string ModId = "UkrainianLocalization";
    private const string Lang = "ukr";
    private const string Culture = "uk";
    private const string SwitchedMarker = "user://UkrainianLocalization.cfg";

    public static void Initialize()
    {
        PluralRules.IsoLangToDelegate[Culture] = Rule;
        Try("language registration", RegisterLanguage);
        Try("font substitution", RegisterFonts);
        Try("first-launch language switch", SwitchOnce);
    }

    private static void Try(string what, Action action)
    {
        try { action(); }
        catch (Exception e) { GD.PrintErr($"[{ModId}] {what} failed: {e}"); }
    }

    private static void RegisterLanguage()
    {
        if (!LocManager.Languages.Contains(Lang)) LocManager.Languages.Add(Lang);

        var cultures = (Dictionary<string, string>)typeof(LocManager)
            .GetField("_cultureCodeByLanguage", BindingFlags.NonPublic | BindingFlags.Static)!.GetValue(null)!;
        cultures[Lang] = Culture;

        // completion.json has no "ukr", so the language list would show a "not fully translated" warning.
        new Harmony($"mikroarhitektura.{ModId}").Patch(
            AccessTools.Method(typeof(LocManager), nameof(LocManager.GetLanguageCompletion)),
            postfix: new HarmonyMethod(typeof(MainFile), nameof(CompletionPostfix)));
    }

    private static void CompletionPostfix(string language, ref float __result)
    {
        if (language == Lang) __result = 1f;
    }

    /// <summary>Runs before LocManager reads the saved language, so the game starts in Ukrainian.</summary>
    private static void SwitchOnce()
    {
        if (Godot.FileAccess.FileExists(SwitchedMarker)) return;
        var settings = SaveManager.Instance.SettingsSave;
        if (settings == null) return;
        settings.Language = Lang;
        SaveManager.Instance.SaveSettings();
        using var f = Godot.FileAccess.Open(SwitchedMarker, Godot.FileAccess.ModeFlags.Write);
        f?.StoreString("switched_to_ukr=1\n");
    }

    private static void RegisterFonts()
    {
        const BindingFlags flags = BindingFlags.NonPublic | BindingFlags.Static;
        var sets = (Dictionary<string, FontPathSet>)typeof(FontManager)
            .GetField("_languageFontPathSets", flags)!.GetValue(null)!;
        var cache = (Dictionary<string, Dictionary<FontType, Font>>)typeof(FontManager)
            .GetField("_localeFonts", flags)!.GetValue(null)!;

        // Fonts go straight into FontManager's cache; the path set only marks the language as substituted.
        cache[Lang] = new Dictionary<FontType, Font>
        {
            [FontType.Regular] = Load("Regular.ttf"),
            [FontType.Bold] = Load("Bold.ttf"),
            [FontType.Italic] = Load("Italic.ttf"),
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
