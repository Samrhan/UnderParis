// Vertical section plane: a deck.gl extension that discards the fragments located on the hidden side of the plane.
// Modelled on ClipExtension (geometry mode), with an orientable half-plane instead of a rectangle.
import {LayerExtension, project} from '@deck.gl/core';
import type {Layer} from '@deck.gl/core';

export interface SectionPlan {
  active: boolean;
  /** point on the plane (lon, lat) */
  point: [number, number];
  /** azimuth of the hidden side, in degrees from north, clockwise */
  azimut: number;
}

// GLSL note: `active` is a reserved word in GLSL ES, hence `enabled` in the uniform block.
const module_ = {
  name: 'sectionPlane',
  dependencies: [project],
  fs: /* glsl */ `
layout(std140) uniform sectionPlaneUniforms {
  vec4 plan;
  float enabled;
} sectionPlane;
`,
  uniformTypes: {plan: 'vec4<f32>', enabled: 'f32'}
} as const;

const injection = {
  'vs:#decl': /* glsl */ `
out vec2 section_position;
`,
  'vs:DECKGL_FILTER_GL_POSITION': /* glsl */ `
  section_position = project_common_position_to_flat_continuous(
    geometry.position, project_common_position_to_flat(project.cameraPosition).x
  );
`,
  'fs:#decl': /* glsl */ `
in vec2 section_position;
`,
  'fs:DECKGL_FILTER_COLOR': /* glsl */ `
  if (sectionPlane.enabled > 0.5 && dot(section_position - sectionPlane.plan.xy, sectionPlane.plan.zw) > 0.0) discard;
`
};

type PropertiesSection = {section?: SectionPlan | null};

export class ExtensionSection extends LayerExtension {
  static extensionName = 'ExtensionSection';
  static defaultProps = {section: null};

  getShaders(this: Layer<PropertiesSection>): unknown {
    return {modules: [module_], inject: injection};
  }

  draw(this: Layer<PropertiesSection>): void {
    const c = this.props.section;
    let plan = [0, 0, 0, 0];
    let active = 0;
    if (c && c.active) {
      const az = (c.azimut * Math.PI) / 180;
      const step = 0.001; // degree: enough for a stable direction in the common space
      const coslat = Math.cos((c.point[1] * Math.PI) / 180);
      const a = this.projectPosition([c.point[0], c.point[1], 0]);
      const b = this.projectPosition([c.point[0] + (Math.sin(az) * step) / coslat, c.point[1] + Math.cos(az) * step, 0]);
      const nx = b[0] - a[0], ny = b[1] - a[1];
      const l = Math.hypot(nx, ny) || 1;
      plan = [a[0], a[1], nx / l, ny / l];
      active = 1;
    }
    this.setShaderModuleProps({sectionPlane: {plan, enabled: active}});
  }
}
