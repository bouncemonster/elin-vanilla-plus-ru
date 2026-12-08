// SellPrice by air1068 (MIT), pinned upstream af6e831c05930473f29dceb8555bc1547803271f.
// Vanilla+ RU1: Russian value label. The author's price calculation is unchanged.
using System;
using System.Reflection;
using BepInEx;
using HarmonyLib;

[assembly: AssemblyVersion("0.1.0.0")]
[assembly: AssemblyInformationalVersion("0.1.0+vanillaplus.ru1")]

namespace SellPrice
{
    internal static class ModInfo
    {
        internal const string Guid = "air1068.elin.sellprice";
        internal const string Name = "SellPrice";
        internal const string Version = "0.1.0";
    }

    [BepInPlugin(ModInfo.Guid, ModInfo.Name, ModInfo.Version)]
    class SellPrice : BaseUnityPlugin
    {
        private void Awake()
        {
            var harmony = new Harmony(ModInfo.Guid);
            harmony.PatchAll();
        }
    }

    [HarmonyPatch(typeof(Thing), "WriteNote")]
    class Thing_WriteNote_Patch
    {
        static void Postfix(Thing __instance, UINote n)
        {
            string label = string.Equals(Lang.langCode, "RU", StringComparison.OrdinalIgnoreCase)
                ? "Ценность: " : "Value: ";
            n.AddText(label + __instance.GetPrice(CurrencyType.Money, false, PriceType.Default, null).ToString(), FontColor.DontChange);
        }
    }
}
