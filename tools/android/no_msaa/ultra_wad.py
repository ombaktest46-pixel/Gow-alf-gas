# Appended to the isolated test payload's alf_fx.py. Never edit installed WADs.
# The two verified smoke DDS records are byte-identical in weapon variants 0 and 5.
SPECS['R_W_EXPLOSIVE5.WAD'] = ('GOW3_ALF_COMBAT_FX', {
    '3454958b13f4ba3553ff958dca89a03901ca030c556645c95bf82d451c909761':
    '79a4d6cf028d749360bef12c4342cbe9f2688096da3f0164f6281ee52bff0f9c'
}, SPECS['R_W_EXPLOSIVE0.WAD'][2])
_base_layers = extend_layers
ULTRA = {'CRN050.WAD': ('WORLD',
                {'03f47260baafa82a1a1db2f2f51ca37aef80fdfa6df42d289ae902f4e61d9d80': 'cc9435ebe839ab9b780fbcfd1301991f5956169af70f9fdd5f83a87478fa55aa'},
                ['TXECA2B4C9.19E3864E.dds',
                 'TXE87CC3AE.091CE0D0.dds',
                 'TX8974FDAE.4EF0B1DA.dds',
                 'TX7A0E4A2D.CF54636E.dds',
                 'TX1710BEE2.0540E381.dds',
                 'TXC0209331.FB92274C.dds']),
 'GAZ100.WAD': ('WORLD',
                {'80ad823fd04bc45fe013bcd046fe136cb8c86abf3965587fb0bdf2f12da50678': '5c76d06d48c572b5feccda38586d3e2f33477f77aaa29b8a94891aa48f3f7532'},
                ['TXFAC52125.D4E8B371.dds',
                 'TXDEF8C82E.9F8F6838.dds',
                 'TXD62E177C.0CBAA4E4.dds',
                 'TX82E1D5AE.6B5A300D.dds',
                 'TXC8CB8A96.49998467.dds',
                 'TX9D7AF9E3.EA414142.dds',
                 'TX64561DA5.EF2B4CEB.dds',
                 'TX5E9BE7BD.CF4F6486.dds']),
 'OLY100.WAD': ('WORLD',
                {'599a4186a838aa78e581ad191dce4fad827c281a7f56996ed09212c7f4d7f60d': '1e17c5408895c7a86bcd64d06371e28c6dba578d1ca0d2b0af891698bdffa9e1',
                 '9d09834e32178eccc4ceaf45727aaa2705f3e06bb196377e6567f940e7bbdd53': '8cdaa692f9e164f546cc994d4cd0ed996866bbdeb3c7d119c504b72118659420'},
                ['TXED050A9A.6391CC4B.dds',
                 'TXDEF8C82E.9F8F6838.dds',
                 'TX82FE1AE7.FCB99DD7.dds',
                 'TX4A8160F8.AC579874.dds',
                 'TX0BC2D254.497C3D1A.dds',
                 'TXCF351935.44C63B6C.dds',
                 'TXC8CB8A96.49998467.dds',
                 'TXC02A4A5F.D592FA0A.dds',
                 'TXBDBD5F8A.5080870D.dds',
                 'TX64561DA5.EF2B4CEB.dds',
                 'TX5E9BE7BD.CF4F6486.dds']),
 'OLYTITAN1.WAD': ('TITAN',
                   {'cbad6c29c93fc86656021fb710e1a9a185a3269ddbc2d04357fe3772f2e8eaaf': '1ff348feb1799fccd0f438f281209885d147a9bd4bfb82b48cbb4d7162eec79d'},
                   ['TXF90A2F22.DF685580.dds',
                    'TXA82CA3BE.6969B9BD.dds',
                    'TX916A8B7B.9B8599DA.dds',
                    'TX63A19B61.BA8A6E68.dds',
                    'TX519EB276.D2241D76.dds']),
 'R_POSEIDON00.WAD': ('BOSS',
                      {'eaea94605519f329846f586f1a82951f801d20f0d617e57dc84d77b68fefa336': '68e7d340ef74be1530c316b1d87db6554089936fff598fb231e06819217945f6'},
                      ['TXCE03C521.2E1834C7.dds',
                       'TXC3E36968.EF5650F5.dds',
                       'TXC05B026D.85CE77FF.dds',
                       'TXC02FB935.A8F371F0.dds',
                       'TXB6857B50.6E0146FF.dds',
                       'TX5407C274.16DFD404.dds',
                       'TX2A5D014D.225989E1.dds']),
 'R_POSMAIN00.WAD': ('BOSS',
                     {'1f1ae6957aaee7406b87b912bda232970b611c167c5f3972f57baa72cd9b0709': '4fe925ae57fa1257f4a1de442fa7d155587ff52bdeab8d35d4d8da75e02fb862'},
                     ['TX4CC11E1C.45D9B667.dds',
                      'TX02942235.B6900F21.dds',
                      'TXD15B943C.302D323A.dds',
                      'TX767F03A7.7D962B19.dds',
                      'TX5D63928B.9F375064.dds',
                      'TX45B31743.F5D04965.dds',
                      'TX3BE77B2C.4CA3480C.dds',
                      'TX06575AB9.6EC7A89F.dds']),
 'TITANFIGHT.WAD': ('TITAN',
                    {'7e4611182009d49d11601b8bf613999dae4ca42113a713ae1ddee1573c35f2e9': 'f22743cc80d9699ca44dc210d240bbfe0cef9c7f7db97e9bdebb685b83b763b2'},
                    ['TX9ACE0393.589638EE.dds'])}

ABSOLUTE = {
  "CRN050.WAD": [
    "WORLD",
    {
      "03f47260baafa82a1a1db2f2f51ca37aef80fdfa6df42d289ae902f4e61d9d80": "8f5ba7a20330deceb605586483496365f6a5efaeb1560524e759c3af6b8df9e7"
    },
    [
      "TXECA2B4C9.19E3864E.dds",
      "TXE87CC3AE.091CE0D0.dds",
      "TX8974FDAE.4EF0B1DA.dds",
      "TX7A0E4A2D.CF54636E.dds",
      "TX1710BEE2.0540E381.dds",
      "TXC0209331.FB92274C.dds",
      "TXDF742A05.9A62935C.dds",
      "TXBD6BE8EB.3A150B93.dds",
      "TXB7FA8A80.E087FCE7.dds",
      "TXAC371499.A446B0B7.dds",
      "TX2553666A.FE2F3CEB.dds",
      "TX0919CEF8.2875000E.dds"
    ]
  ],
  "GAZ100.WAD": [
    "WORLD",
    {
      "80ad823fd04bc45fe013bcd046fe136cb8c86abf3965587fb0bdf2f12da50678": "5182ea432cfd71caafa7b541607d60b809857fdcdf46b19a55a06e38a905fd0f"
    },
    [
      "TXFAC52125.D4E8B371.dds",
      "TXDEF8C82E.9F8F6838.dds",
      "TXD62E177C.0CBAA4E4.dds",
      "TX82E1D5AE.6B5A300D.dds",
      "TXC8CB8A96.49998467.dds",
      "TX9D7AF9E3.EA414142.dds",
      "TX64561DA5.EF2B4CEB.dds",
      "TX5E9BE7BD.CF4F6486.dds",
      "TXE9A4C525.BE7AB24D.dds",
      "TXE58487D0.16FBCA59.dds",
      "TXCF3BC54C.1F3AC4F8.dds",
      "TXC98A9F3A.22B8A1FF.dds",
      "TXC59AEB34.47ED1BCB.dds",
      "TXC1A22FB6.7E21AF7E.dds",
      "TXBB61ECA4.1BE603DD.dds",
      "TXAE9DBD73.670B8534.dds",
      "TXABEC98BB.880CC2A6.dds",
      "TXA906D9F4.AC4FA62A.dds",
      "TXA3855F0F.52EB53EF.dds",
      "TXA09F4F4B.6F67EBD7.dds",
      "TX9EE2A81B.0F6AD3D1.dds",
      "TX7CCDF84D.1AC041C3.dds",
      "TX760845D9.E631052B.dds",
      "TX6DC0FB62.8512252B.dds",
      "TX6C280E6F.CD64FCD7.dds",
      "TX6B0DA682.3FCB4EFD.dds",
      "TX62FDE00A.0E0B64CA.dds",
      "TX62582DA3.C0C50902.dds",
      "TX60DA65C8.FE2B0B82.dds",
      "TX5CD754AF.EF155563.dds",
      "TX5856F871.5B8D59D1.dds",
      "TX50365B0F.B803106D.dds",
      "TX4C3ED08B.9EA204DB.dds",
      "TX4B206966.1E2BBBC0.dds",
      "TX4B1A8AB7.0D00C1E1.dds",
      "TX45E7C92E.A90C5B8C.dds",
      "TX3CEC5D8C.D468F093.dds",
      "TX3AF26B45.37DC7777.dds",
      "TX3A71CDF4.D631858C.dds",
      "TX3A28C368.023B2D54.dds",
      "TX3777FEFF.37F383A9.dds",
      "TX357D7C7F.70EC8EC1.dds",
      "TX3285560C.7CC07500.dds",
      "TX2A3EE3B6.1DE158B4.dds",
      "TX23078CB2.6E11E87D.dds",
      "TX22D37C2D.2AD0E099.dds",
      "TX1EA1B669.DF050DF5.dds",
      "TX1D4EDD56.4BFB6139.dds",
      "TX182B3EA7.B9AEB7C9.dds",
      "TX1792EA55.F18C96CB.dds"
    ]
  ],
  "OLY100.WAD": [
    "WORLD",
    {
      "599a4186a838aa78e581ad191dce4fad827c281a7f56996ed09212c7f4d7f60d": "8e989f2f978739b82ec9b53d658048aa18fa7632fff62f6ff145270c37f4abea",
      "9d09834e32178eccc4ceaf45727aaa2705f3e06bb196377e6567f940e7bbdd53": "fbbc0d029acc7879964c5b101af803c30434cbcc912137bd0e3c428faf0d0bbb"
    },
    [
      "TXED050A9A.6391CC4B.dds",
      "TXDEF8C82E.9F8F6838.dds",
      "TX82FE1AE7.FCB99DD7.dds",
      "TX4A8160F8.AC579874.dds",
      "TX0BC2D254.497C3D1A.dds",
      "TXCF351935.44C63B6C.dds",
      "TXC8CB8A96.49998467.dds",
      "TXC02A4A5F.D592FA0A.dds",
      "TXBDBD5F8A.5080870D.dds",
      "TX64561DA5.EF2B4CEB.dds",
      "TX5E9BE7BD.CF4F6486.dds",
      "TXE9A4C525.BE7AB24D.dds",
      "TXCD3B07F1.536F080F.dds",
      "TXC98A9F3A.22B8A1FF.dds",
      "TXC46C2DF7.AB963412.dds",
      "TXC1A22FB6.7E21AF7E.dds",
      "TXAE9DBD73.670B8534.dds",
      "TXABEC98BB.880CC2A6.dds",
      "TXA3855F0F.52EB53EF.dds",
      "TXA09F4F4B.6F67EBD7.dds",
      "TX9EE2A81B.0F6AD3D1.dds",
      "TX84249AF4.C49AE889.dds",
      "TX7CCDF84D.1AC041C3.dds",
      "TX760845D9.E631052B.dds",
      "TX6DC0FB62.8512252B.dds",
      "TX6C280E6F.CD64FCD7.dds",
      "TX6B0DA682.3FCB4EFD.dds",
      "TX63324D96.B637F969.dds",
      "TX62FDE00A.0E0B64CA.dds",
      "TX60DA65C8.FE2B0B82.dds",
      "TX59390D63.681345D9.dds",
      "TX5856F871.5B8D59D1.dds",
      "TX50365B0F.B803106D.dds",
      "TX4C3ED08B.9EA204DB.dds",
      "TX4B206966.1E2BBBC0.dds",
      "TX4A60E271.3264F527.dds",
      "TX4665A629.5C5592AF.dds",
      "TX45E7C92E.A90C5B8C.dds",
      "TX3FDD3BC6.C5C594C4.dds",
      "TX3AF26B45.37DC7777.dds",
      "TX3A71CDF4.D631858C.dds",
      "TX3A28C368.023B2D54.dds",
      "TX357D7C7F.70EC8EC1.dds",
      "TX3285560C.7CC07500.dds",
      "TX2A3EE3B6.1DE158B4.dds",
      "TX23078CB2.6E11E87D.dds",
      "TX22D37C2D.2AD0E099.dds",
      "TX1EA1B669.DF050DF5.dds",
      "TX182B3EA7.B9AEB7C9.dds",
      "TX1792EA55.F18C96CB.dds",
      "TX12BF83CB.1D580823.dds",
      "TX05BF921B.1E79F6D3.dds"
    ]
  ],
  "OLYTITAN1.WAD": [
    "TITAN",
    {
      "cbad6c29c93fc86656021fb710e1a9a185a3269ddbc2d04357fe3772f2e8eaaf": "983b4cc4f12d0a4638d0c0fb22bd06b8e9a1de0613e864b83cb1becc423cb2bc"
    },
    [
      "TXF90A2F22.DF685580.dds",
      "TXA82CA3BE.6969B9BD.dds",
      "TX916A8B7B.9B8599DA.dds",
      "TX63A19B61.BA8A6E68.dds",
      "TX519EB276.D2241D76.dds",
      "TXE310FE53.3A38022C.dds"
    ]
  ],
  "R_POSEIDON00.WAD": [
    "BOSS",
    {
      "eaea94605519f329846f586f1a82951f801d20f0d617e57dc84d77b68fefa336": "983d8bb61629a26fd5254267c1bc7b513f2438f84b8eb9a75c11cf703241505f"
    },
    [
      "TXCE03C521.2E1834C7.dds",
      "TXC3E36968.EF5650F5.dds",
      "TXC05B026D.85CE77FF.dds",
      "TXC02FB935.A8F371F0.dds",
      "TXB6857B50.6E0146FF.dds",
      "TX5407C274.16DFD404.dds",
      "TX2A5D014D.225989E1.dds"
    ]
  ],
  "R_POSMAIN00.WAD": [
    "BOSS",
    {
      "1f1ae6957aaee7406b87b912bda232970b611c167c5f3972f57baa72cd9b0709": "afb45e9ef3b65f710a035d7c24c4faa94a95c9c0a256199553bc3c9fc4795dd6"
    },
    [
      "TX4CC11E1C.45D9B667.dds",
      "TX02942235.B6900F21.dds",
      "TXD15B943C.302D323A.dds",
      "TX767F03A7.7D962B19.dds",
      "TX5D63928B.9F375064.dds",
      "TX45B31743.F5D04965.dds",
      "TX3BE77B2C.4CA3480C.dds",
      "TX06575AB9.6EC7A89F.dds",
      "TXF1042312.9540F109.dds",
      "TXEB1B3BF8.810D49D0.dds",
      "TXE96254FD.AD27384B.dds",
      "TXDCD61727.5CAC316F.dds",
      "TXD9C107E0.12CF6AD7.dds",
      "TXD131D714.B017AA34.dds",
      "TXC741BF98.6AAB1F58.dds",
      "TXC5D739B6.5EA58205.dds",
      "TXB947FC0B.49D6CF61.dds",
      "TXB7D18B53.AFE65DB4.dds",
      "TXB4CBC8FC.6AEA9DC6.dds",
      "TXAC70CEB7.86AEDFC7.dds",
      "TXA257031F.616B2D4A.dds",
      "TXA0EAD1C4.ACAAC8DD.dds",
      "TX9DD6BF37.ACB26267.dds",
      "TX94166DA8.21B7FC8B.dds",
      "TX93758C46.57A77A1B.dds",
      "TX8E5B8198.F530177C.dds",
      "TX840C708F.F12C3647.dds",
      "TX7C95921C.CCDFBB4F.dds",
      "TX72E9DDB1.84E2D842.dds",
      "TX67161D67.F60D25C6.dds",
      "TX660D8990.E74CD6CB.dds",
      "TX60B2613F.36B429E5.dds",
      "TX5CECF1CC.6AF5C9B1.dds",
      "TX535B474B.71EB20D0.dds",
      "TX48EF8FE2.33AE405E.dds",
      "TX38015717.A357D57E.dds",
      "TX37C5C938.D3235B54.dds",
      "TX31D841A9.0D8A9D4E.dds",
      "TX242A6382.CFDD6F13.dds",
      "TX22F0C9AD.8BEF6D42.dds",
      "TX18F1B4EE.BACD972C.dds",
      "TX121A798D.50EDC661.dds",
      "TX0F7244BC.A7EE7501.dds",
      "TX0E2D14F8.A06A0ABE.dds",
      "TX076DEBC7.B01EBF2A.dds",
      "TX02717C4E.695DBB29.dds"
    ]
  ],
  "TITANFIGHT.WAD": [
    "TITAN",
    {
      "7e4611182009d49d11601b8bf613999dae4ca42113a713ae1ddee1573c35f2e9": "27bbe185adc500c79b5c2fc98b2cb70bb32ede9cb93f941462c0060f26097ade"
    },
    [
      "TX9ACE0393.589638EE.dds",
      "TXFDB0F14D.F3CD4616.dds",
      "TXFA0781CD.CD56FC79.dds",
      "TXE05082C3.9AA2921F.dds",
      "TXD561E3B7.C05C7BA7.dds",
      "TXD42018A5.50375CA0.dds",
      "TXD31E7399.C791183B.dds",
      "TXC654BEF8.E7ED966D.dds",
      "TXBB9564B9.4D075676.dds",
      "TXA4835ABA.47B644B4.dds",
      "TXA40306B1.4EA0C3F9.dds",
      "TX9864D8D0.2BEF8C22.dds",
      "TX96711652.4D76BDEE.dds",
      "TX8619DA6B.B5D5AEE2.dds",
      "TX5F060B57.BA24D77F.dds",
      "TX50BF23AF.B1CD8E24.dds",
      "TX3BECF50B.2DD0474D.dds",
      "TX2FF5D017.08B268C0.dds",
      "TX2FD84D12.04CCBC97.dds",
      "TX2D12B062.60FA47DD.dds",
      "TX1AB6CC71.11D26CB0.dds"
    ]
  ],
  "R_CERBERUS00.WAD": [
    "ENEMY",
    {
      "040db540d92ad20a8b56ffb898f365ea768f663d69b33ac8ac933a164a556749": "b134a72e18a454faadc090cbfe030b5cf89c988b29f6edcdb11d785446f404c3"
    },
    [
      "TX9E182643.C614316E.dds",
      "TX8DFC492B.D7A890A6.dds",
      "TX4A104642.F3349159.dds",
      "TX4395E116.C8DD1FEE.dds",
      "TXF7A75AF0.26A60247.dds",
      "TXF1DB8073.6679759C.dds",
      "TXEAA70C3C.C2FE2D1C.dds",
      "TXC8C02417.022F6C55.dds",
      "TXBEB53958.0FB769D9.dds",
      "TXA43E6A78.1FF0D0E7.dds",
      "TX9FB13539.5919F25C.dds",
      "TX9E7AFF1B.68202302.dds",
      "TX8595B966.31E855D7.dds",
      "TX77F8D66A.88186D72.dds",
      "TX5F3FCC5C.F4343C17.dds",
      "TX5E59B626.B15697F4.dds",
      "TX5E4CD48E.76C2B658.dds",
      "TX54C451CD.305B1885.dds",
      "TX38C23049.978A65E1.dds",
      "TX383F1EAD.A1A77B41.dds",
      "TX294F0323.691F9A61.dds"
    ]
  ],
  "R_CYCLOPS00.WAD": [
    "ENEMY",
    {
      "5b13486dacc0e6e35d376066ec3d58c0f3fef1291e787d73c1f5ebefc847aca6": "ad7f036152ca3ea33de110f83b3532ea1fcd208a4ee805652074bd12bea6400f"
    },
    [
      "TXEAD6B1E6.7FA9DCBE.dds",
      "TX95DA4421.CBE72846.dds",
      "TXFBED36B2.E7C4987F.dds",
      "TXA8AE6E74.E124F516.dds",
      "TX516D40AD.4A7DF7EB.dds",
      "TX1845C6C8.791C50E7.dds"
    ]
  ],
  "R_HADESBIG.WAD": [
    "BOSS",
    {
      "917a9cb1f6be39cb4fde8f44f1680b90332178b1a7733a836e4377093780d257": "471bc2ec3648c09d714563edfd92a9584acdbf615d314b5b47982722ee9f88cd"
    },
    [
      "TX98BC54A1.08E85C07.dds",
      "TX7FD35866.6EB41B1C.dds",
      "TX79CF55C7.B4835DEE.dds",
      "TX5C4DC332.CEFBD2EA.dds",
      "TX3D5E6DB8.416B999D.dds",
      "TX0585E10F.CB69A9E3.dds",
      "TX02942235.B6900F21.dds",
      "TXEEF37A02.BA43CB73.dds",
      "TXEAD6B1E6.7FA9DCBE.dds",
      "TX9B5239A6.4D59A287.dds",
      "TX957EB72E.369E422A.dds",
      "TX896E9423.DDF1BC69.dds",
      "TX42C9CCD9.52707DDB.dds",
      "TX34095AA4.F8F40719.dds",
      "TX23A9AD3B.709CA452.dds",
      "TXD94D1820.A2339E3B.dds",
      "TXA83989C7.5813692C.dds",
      "TXA143B7FD.F9E9FA9C.dds",
      "TX7FC11365.AB185B71.dds",
      "TX7A57B269.DB14A431.dds",
      "TX6584C770.7BB54B35.dds",
      "TX1D888FE4.34FF7588.dds"
    ]
  ],
  "R_HARPY00.WAD": [
    "ENEMY",
    {
      "8ce3ec133d2336233c7a5d8fbcde0ea90ff53d5b8eab48f78e8fb74c58b1f443": "506dbd30723baafe2e62dbd75550271a39030c761cfa86890f0bfbef7f72f796"
    },
    [
      "TXF3634E13.9D83F6C0.dds",
      "TXD5A39078.399D6206.dds",
      "TXA7974E1A.748CA3AC.dds",
      "TX1CD2E001.708BB230.dds",
      "TX1BF24F1E.A731AD6D.dds",
      "TX18C9DB16.26F7D3AB.dds",
      "TXF12C13BA.BB3FCDBA.dds",
      "TXC282224E.907FED66.dds",
      "TXC0CE4749.3C5D9027.dds",
      "TX9A86EEF3.366DAB84.dds",
      "TX4D6B45F9.3F657D83.dds",
      "TX39B82D25.17BB50CB.dds"
    ]
  ],
  "R_HERO00.WAD": [
    "HERO",
    {
      "fdd60c8bd92cbfffdc303428da52d1b857f6b9ff890bb16dee9edbd116dbb842": "b4b58cff2205dc0e7124ea32c98546381d2f599763a93a63a6c794b9fc2ad9c8"
    },
    [
      "TX8E95CCF5.19F8E55A.dds",
      "TX4A104642.F3349159.dds",
      "TX4395E116.C8DD1FEE.dds",
      "TX3DEC657A.5633D663.dds",
      "TXF1DB8073.6679759C.dds",
      "TXE90D274D.FDB1BC40.dds",
      "TXE3FF895B.EF07B012.dds",
      "TXC8C02417.022F6C55.dds",
      "TXBEB53958.0FB769D9.dds",
      "TX9FB13539.5919F25C.dds",
      "TX7D077921.CDCB4AF7.dds",
      "TX5F3FCC5C.F4343C17.dds",
      "TX5E0414E9.479EEC2E.dds",
      "TX2E5E7D75.DA8083B2.dds",
      "TX294F0323.691F9A61.dds"
    ]
  ],
  "R_MINOTAUR00.WAD": [
    "ENEMY",
    {
      "214365c6e594a7c87c915c5e5dd3de0da0abc6b0f9f374cdb87653f7e4caef70": "24e439f8cedabf5826d3074adeb543cef0545626d82fc3bdb8d2906d77e74a48"
    },
    [
      "TXB98CA9F0.98D4E6AD.dds",
      "TX9F0E7D5A.93352B19.dds",
      "TX96A2F6C5.ECB5ADEB.dds",
      "TX6D4E5A59.596FC871.dds",
      "TX56226088.80BA9799.dds",
      "TX51D3D5CA.7B75356C.dds",
      "TX39143E0F.F29837FF.dds",
      "TX307C0A53.92F2DF21.dds",
      "TX0176109A.3826ED60.dds",
      "TXC6B432B8.CCCF0186.dds",
      "TX9C7406B5.372FE0EB.dds",
      "TX8D7A4A07.74E3C7BE.dds",
      "TX8636CEAF.41CD2213.dds",
      "TX77B7A00C.42101926.dds",
      "TX70AFC583.6802D90E.dds",
      "TX5CC19824.0A0F12D8.dds"
    ]
  ],
  "R_POSHORSE00.WAD": [
    "BOSS",
    {
      "b331e3af9bae44d96f66a218cdd13f0a19b436abb0e94eebbcebf20540737759": "45b98035e71e5d892a0e663e9f1998d39fe4925702fb5f8017f53a988a6ad699"
    },
    [
      "TXD670F69B.62BAF068.dds",
      "TX98BC54A1.08E85C07.dds",
      "TX63CD9ABC.27A75ECE.dds",
      "TX3D5E6DB8.416B999D.dds",
      "TX0C2AC215.AE22C883.dds",
      "TX0585E10F.CB69A9E3.dds",
      "TXB67BBA0A.595BD936.dds",
      "TX8E5A44D8.2257F4A4.dds",
      "TX896E9423.DDF1BC69.dds",
      "TX767F03A7.7D962B19.dds",
      "TX5D63928B.9F375064.dds",
      "TX23A9AD3B.709CA452.dds",
      "TXF1042312.9540F109.dds",
      "TXDADA7399.441CB829.dds",
      "TXD50400B2.9D2499A2.dds",
      "TXD2B495B5.8CCAC2AD.dds",
      "TXB4CBC8FC.6AEA9DC6.dds",
      "TX93758C46.57A77A1B.dds",
      "TX0F7244BC.A7EE7501.dds"
    ]
  ],
  "R_ZEUS00.WAD": [
    "BOSS",
    {
      "b9bbf45d0763c79def1e7655be7ef39cc519ef8461d29cb2f02ff4187dce2d35": "dfd506e84c4f7110afda6e921dc13fffd0ab7f3e950af1b010e44cc8f6d532a0"
    },
    [
      "TXAAAA3083.9CEF7008.dds",
      "TXF90A2F22.DF685580.dds",
      "TXA82CA3BE.6969B9BD.dds",
      "TXA0A1CB5B.13B90A5A.dds",
      "TX9F6DC52F.44129CFB.dds",
      "TX916A8B7B.9B8599DA.dds",
      "TX70B62A78.7C6B4C8B.dds",
      "TX63A19B61.BA8A6E68.dds",
      "TX519EB276.D2241D76.dds",
      "TX51911822.C652EF07.dds",
      "TX2FD307DE.17831D92.dds",
      "TX25CE4EC9.273DCEEF.dds",
      "TXE9E8A4DA.D3FC37FD.dds",
      "TXCAEF1CD1.EB2F2C82.dds",
      "TX98ED5B7C.4FC9D34B.dds",
      "TX8B749413.0AD708AA.dds",
      "TX6A1F04A4.872D65DB.dds",
      "TX65D2AE58.9CE29728.dds",
      "TX60B9ABB0.84F5A23D.dds",
      "TX5D48A15D.313B1EAF.dds",
      "TX593E7F54.73D1210D.dds",
      "TX57EE5DAB.A576F1A3.dds"
    ]
  ],
  "POS050.WAD": [
    "WORLD",
    {
      "fe40ccce94b02f21714f472765d91930b86651110c0180e7807828f0a9a20d27": "a85a4234c7939a06f2bf62a74465031a4027d0035f4be043143c4f56adf0df8f"
    },
    [
      "TXFD733E4F.C41B0DBB.dds",
      "TXF9192D4B.96352C62.dds",
      "TXE7E1664B.2E0BBEF7.dds",
      "TXE657A982.8035531B.dds",
      "TXE51C6AA3.CA876655.dds",
      "TXE4FFD1EE.6488A4F3.dds",
      "TXE001B7E4.D589C0A8.dds",
      "TXDC8CD0D8.C9CD7001.dds",
      "TXD761ECED.74EBB482.dds",
      "TXC429C9F6.0A82FABC.dds",
      "TXB240CFE7.947EC8E6.dds",
      "TXAEDB903A.6B557578.dds",
      "TXA320FB05.7A54C87F.dds",
      "TXA2FF2B4F.32BB2E40.dds",
      "TX9B4F9C0E.A2445E83.dds",
      "TX9ACE0393.589638EE.dds",
      "TX98BC54A1.08E85C07.dds",
      "TX95FFC61E.7B2AA13A.dds",
      "TX7BB63A97.F7FBE14A.dds",
      "TX789ED060.DA6F3FDD.dds",
      "TX767C72CD.634A20A4.dds",
      "TX722EE894.D5C6B675.dds",
      "TX716AE48C.3E86863B.dds",
      "TX6AFD4FD9.81567256.dds",
      "TX5FB4CAD5.8B00AC69.dds",
      "TX5C4DC332.CEFBD2EA.dds",
      "TX599B8848.D95DE6FD.dds",
      "TX5440B6C3.B8BFDEB0.dds",
      "TX51E7E0AE.6CAFED5F.dds",
      "TX51289689.5F2E112C.dds",
      "TX4F340259.F6E125E5.dds",
      "TX4D3D3DBB.F675DDED.dds",
      "TX48D89478.6AD2F6D6.dds",
      "TX440A6867.4A2AB6A2.dds",
      "TX3D5E6DB8.416B999D.dds",
      "TX39B53136.C515607A.dds",
      "TX36005529.D29DACD2.dds",
      "TX3420A002.C6573E9D.dds",
      "TX27A418FB.48D1B06E.dds",
      "TX26C80D3E.ED8305BD.dds",
      "TX201E42D0.7355506C.dds",
      "TX11C8CB61.75C4B7A5.dds",
      "TX0C9C67A5.72DDCB2A.dds",
      "TX0C5DD9DD.8892CD24.dds",
      "TX06638BF5.27618DBC.dds",
      "TX0585E10F.CB69A9E3.dds",
      "TX02942235.B6900F21.dds",
      "TXFF635EDA.A3253DF3.dds",
      "TXFD01E4C0.614E6A71.dds",
      "TXF4568751.D8030676.dds",
      "TXEC0F04EA.3ADD1284.dds",
      "TXEAD6B1E6.7FA9DCBE.dds",
      "TXE0A3D9BC.C1FA3958.dds",
      "TXD8C83914.4E3556ED.dds",
      "TXD51D34E2.C3CDE96D.dds",
      "TXCD4F9336.121E2D2F.dds",
      "TXC49015AB.70B58585.dds",
      "TXB5006F43.8F1F744D.dds",
      "TXB4B99136.4B8933E1.dds",
      "TXB1EE7938.DE8B3676.dds",
      "TXAE9BB5E8.64A86078.dds",
      "TXA41A5647.7B5FB536.dds",
      "TX9C18D753.DD4E5F65.dds",
      "TX99AF82FE.29CF415F.dds",
      "TX8DFC492B.D7A890A6.dds",
      "TX896E9423.DDF1BC69.dds",
      "TX7E161B64.62E91634.dds",
      "TX7AD3BBED.2A51DE79.dds",
      "TX78D2AEC7.18132A67.dds",
      "TX758EE228.CCB03410.dds",
      "TX74E81D64.D8CFA65B.dds",
      "TX74B02B31.0BD94F3B.dds",
      "TX6C0A9BE2.49A87C9E.dds",
      "TX64919140.874D4121.dds",
      "TX634BAA36.2C8AEAE3.dds",
      "TX55A8525A.AEC18704.dds",
      "TX54DDA09C.25286BE5.dds",
      "TX52B6A701.D3955B1C.dds",
      "TX4B052129.0838A170.dds",
      "TX4650A394.723D5D3E.dds",
      "TX3C38DDD7.AA5AD492.dds",
      "TX3A1A31EA.50C8C931.dds",
      "TX38CBB5B8.D6A94E89.dds",
      "TX23A9AD3B.709CA452.dds",
      "TX22509E0A.72ADA3B4.dds",
      "TX1C70C8A1.0B7B739D.dds",
      "TX18A2EB52.DF3DA774.dds",
      "TX13B6CB90.1EDB7A36.dds",
      "TX0E025C99.9A6F3A77.dds",
      "TX0C33BC11.6D554CE1.dds",
      "TX06F321DE.4DC4BE08.dds",
      "TX02B367F1.DC429161.dds",
      "TXFDB0F14D.F3CD4616.dds",
      "TXFC49A50B.25D43A99.dds",
      "TXFA0781CD.CD56FC79.dds",
      "TXE05082C3.9AA2921F.dds",
      "TXDD6EC866.5755888C.dds",
      "TXDC181FF6.9D0A93F5.dds",
      "TXD561E3B7.C05C7BA7.dds",
      "TXD50400B2.9D2499A2.dds",
      "TXCB26BA22.81A3894E.dds",
      "TXC654BEF8.E7ED966D.dds",
      "TXBB9564B9.4D075676.dds",
      "TXB42F0BB8.84C8F527.dds",
      "TXA40306B1.4EA0C3F9.dds",
      "TX997CF7C5.AC91A94E.dds",
      "TX9864D8D0.2BEF8C22.dds",
      "TX96711652.4D76BDEE.dds",
      "TX8619DA6B.B5D5AEE2.dds",
      "TX67161D67.F60D25C6.dds",
      "TX5F060B57.BA24D77F.dds",
      "TX50BF23AF.B1CD8E24.dds",
      "TX50468156.DDA15B2B.dds",
      "TX3BECF50B.2DD0474D.dds",
      "TX343A83E3.B983049A.dds",
      "TX2FF5D017.08B268C0.dds",
      "TX2D12B062.60FA47DD.dds",
      "TX2CA0B493.729C7AED.dds",
      "TX2BFF014E.924EF21B.dds",
      "TX1AB6CC71.11D26CB0.dds",
      "TX0F7244BC.A7EE7501.dds"
    ]
  ],
  "POSSKYBOX_050.WAD": [
    "WORLD",
    {
      "a754d7520452b6e6376f88f9be951b7486afad01445c932b3544d5c9f052da36": "224a224109082811e444a918f483c5870c502e667515219a3a6275d057e82226"
    },
    [
      "TX9843855F.75827352.dds",
      "TX7F627DF2.909BD3B3.dds",
      "TX5E617D98.8F59E01A.dds",
      "TX4A7ADB9C.677A95FC.dds",
      "TX5BA74189.1B219499.dds"
    ]
  ],
  "R_GRUNT03.WAD": [
    "ENEMY",
    {
      "ffc4aa70068ba0ff43039628803bc388ad300b0af0640db5753f9a29f20b9ddb": "6104a155ece51fbed0cdf49908dec4556a9ec75ec5b6bd3b2360322ba0db4816"
    },
    [
      "TXFCD2091D.EE51C633.dds",
      "TX7CA53CDC.9FCEDC6E.dds",
      "TX7661EA5F.1EA643E1.dds",
      "TXF9350ED7.D93BAD49.dds",
      "TXDB5995BB.4A34EF39.dds",
      "TXB9084065.4DA68105.dds",
      "TXAE18B2A2.DC248A7C.dds",
      "TXA5069790.83367256.dds"
    ]
  ]
}

def trim_material(data, name, shift=4):
    if shift not in (4,5):
        raise ValueError('Unsupported mip count')
    # LE texture record, DDS header and BC1 levels in descending size.
    if (len(data) < 204 or data[:4] != b'\x07\x00\x01\x00'
            or data[4:60].split(b'\0',1)[0] != name.encode('ascii')
            or data[76:84] != b'DDS |\0\0\0' or data[160:164] != b'DXT1'
            or struct.unpack_from('<I', data, 188)[0]):
        raise ValueError('Expected a named BC1 2D texture')
    h,w,linear,depth,count = struct.unpack_from('<5I', data, 88)
    if w != h or w not in (512,1024,2048) or linear or depth or count != w.bit_length()-1:
        raise ValueError('Unexpected DDS geometry')
    sizes = [((max(1,w >> i)+3)//4)**2*8 for i in range(count)]
    if len(data) != 204 + sum(sizes):
        raise ValueError('Invalid BC1 mip chain')
    header = bytearray(data[:204])
    struct.pack_into('<II',header,88,h>>shift,w>>shift)
    struct.pack_into('<I',header,104,count-shift)
    return bytes(header) + data[204+sum(sizes[:shift]):]

def repack_materials(source, dest, names, shift=4):
    todo = set(names)
    sizes = {}
    with open(source,'rb') as src, open(dest,'wb') as out:
        for header,kind,name,size,payload in records(src):
            if kind==0xd0001 and name in names:
                if name not in todo:
                    raise ValueError('Duplicate texture')
                todo.remove(name)
                payload = trim_material(payload[:size],name,shift)
                side = struct.unpack_from('<I',payload,88)[0]
                sizes[side] = sizes.get(side,0)+1
                header = header[:4]+struct.pack('<I',len(payload))+header[8:]
                payload += bytes(-len(payload)%16)
            out.write(header)
            out.write(payload)
    if todo:
        raise ValueError('Missing material')
    return sizes

def extend_layers(game,out,layers,*,child,mod_files,game_path):
    result = _base_layers(game,out,layers,child=child,mod_files=mod_files,game_path=game_path)
    full = os.getenv('ALF56_WAD_FULL')
    absolute = (full == '1') if full in ('0','1') else os.getenv('ALF5_ABSOLUTE') == '1'
    catalog = ABSOLUTE if absolute else ULTRA
    targets = {k:v for k,v in catalog.items() if os.getenv('ALF4_'+v[0])=='1'}
    if not targets:
        return result
    flat = not child(game,'dvdroot_ps4').is_dir()
    prefix = Path('EXEC/WAD/PS4_LE') if flat else Path('dvdroot_ps4/EXEC/WAD/PS4_LE')
    overrides = {}
    for _,layer in result:
        for rel,path in mod_files(layer,game):
            overrides[game_path(rel,flat).as_posix().casefold()] = path
    result = list(result)
    coverage = dict(HERO=0, ENEMY=0, BOSS=0, TITAN=0, WORLD=0)
    patched = saved = 0
    folder = game
    for part in prefix.parts:
        folder = child(folder,part)
    try:
        inventory = sum(p.is_file() and p.suffix.casefold()=='.wad' for p in folder.iterdir())
    except OSError:
        inventory = -1
    for name,(group,hashes,names) in targets.items():
        rel = prefix/name
        try:
            source = overrides.get(rel.as_posix().casefold())
            if source is None:
                source = game
                for part in rel.parts:
                    source = child(source,part)
            key = digest(source)
            if key not in hashes:
                raise ValueError('Unrecognized WAD digest')
            expected = hashes[key]
            shift = 5 if absolute and group!='HERO' else 4
            root = Path(out)/'alf-material-v1'/expected
            dest = root/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.is_file() or digest(dest)!=expected:
                with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
                    temp=Path(tmp.name)
                try:
                    sizes = repack_materials(source,temp,names,shift)
                    if digest(temp)!=expected:
                        raise ValueError('Output SHA256 mismatch')
                    os.replace(temp,dest)
                    for side,count in sizes.items():
                        print(f'ALF5_DDS wad={name} format=BC1 width={side} height={side} count={count}',file=sys.stderr)
                finally:
                    temp.unlink(missing_ok=True)
            # A generated FX layer contains one file. Only retire its intermediate
            # mount once its exact bytes were used and the combined hash passed.
            fx_name = 'ALF FX ' + name
            combined = any(label == fx_name and base/rel == source for label,base in result)
            if combined:
                result = [(label,base) for label,base in result
                          if not (label == fx_name and base/rel == source)]
                print(f'ALF51_COMBINED wad={name} fx=1 materials={len(names)}',file=sys.stderr)
            result.append(('ALF4_'+group+'_'+name,root))
            coverage[group] += len(names)
            patched += 1
            saved += source.stat().st_size-dest.stat().st_size
            print(f'ALF_EXP4_WAD verified={name} group={group} size={dest.stat().st_size} trim={shift} textures={len(names)} saved={source.stat().st_size-dest.stat().st_size}',file=sys.stderr)
        except (OSError, ValueError, struct.error) as error:
            print(f'ALF_EXP4_WAD skipped={name} reason={error}',file=sys.stderr)
    print('ALF53_COVERAGE inventory={} verified_wads={} textures={} hero={} enemy={} boss={} titan={} world={} bytes_saved={} scene_coverage=unverified'.format(
        inventory, patched, sum(coverage.values()), coverage['HERO'], coverage['ENEMY'], coverage['BOSS'],
        coverage['TITAN'], coverage['WORLD'], saved), file=sys.stderr)
    return result
