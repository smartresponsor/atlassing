<?php

declare(strict_types=1);

namespace App\Atlassing\Tests;

use App\Atlassing\Kernel;
use PHPUnit\Framework\TestCase;

final class AtlasKernelRoutingTest extends TestCase
{
    public function testStandaloneKernelLoadsTheOwnerSurfaceRouteMetadata(): void
    {
        $kernel = new Kernel('test', true);
        $kernel->boot();

        try {
            $routes = $kernel->getContainer()->get('router')->getRouteCollection();
            $index = $routes->get('atlassing_atlas_index');
            $component = $routes->get('atlassing_atlas_component');
            self::assertNotNull($index);
            self::assertNotNull($component);
            self::assertSame('/atlassing/atlas', $index->getPath());
            self::assertSame(['GET'], $index->getMethods());
            self::assertSame('atlas/index', $index->getDefault('_surface'));
            self::assertSame('/atlassing/atlas/component/{slug}', $component->getPath());
            self::assertSame('atlas/component', $component->getDefault('_surface'));
        } finally {
            $kernel->shutdown();
        }
    }
}
